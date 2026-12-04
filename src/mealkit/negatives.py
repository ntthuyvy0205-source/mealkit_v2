"""Lấy mẫu âm cho huấn luyện và tạo tập ứng viên cho đánh giá.

Quy ước quan trọng:
  * "chưa quan sát" (unobserved) KHÔNG đồng nghĩa với "không thích": mẫu âm giả định chỉ là
    giả định huấn luyện; phản hồi âm thật chỉ là loai_phan_hoi == "am" (1-2 sao).
  * Ứng viên hợp lệ tại mốc: công thức đã đăng <= mốc và người dùng chưa từng tương tác trước mốc.
  * Tập ứng viên đánh giá lồng nhau (nested): 49 ⊂ 99 ⊂ 499 ⊂ 999 ⊂ 4999 (cùng một hoán vị ngẫu nhiên
    theo (seed, mốc, người dùng)), nên chênh lệch giữa các kích thước không do may rủi lấy mẫu khác nhau.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

import numpy as np
import pandas as pd

from .config import CauHinh
from .features import BoiCanh

CHIEN_LUOC = ("ngau_nhien", "pho_bien", "quan_sat", "kho", "hon_hop")


def bam(u: np.ndarray, i: np.ndarray, seed: int) -> np.ndarray:
    """Băm (u, i, seed) -> số thực [0,1) (splitmix64): thứ tự ngẫu nhiên tái lập, độc lập kích thước lấy mẫu."""
    z = (u.astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)) ^ (i.astype(np.uint64) * np.uint64(0xBF58476D1CE4E5B9)) \
        ^ np.uint64((int(seed) * 0x94D049BB133111EB) % (1 << 64))
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def _rng(seed: int, *khoa: int) -> np.random.Generator:
    return np.random.default_rng([int(seed)] + [int(k) for k in khoa])


# ---------------------------------------------------------------- tập ứng viên đánh giá
@dataclass
class UngVien:
    nguoi: np.ndarray                 # (n,) chỉ số người dùng
    gt: List[np.ndarray]              # Ground Truth từng người (đã sắp tăng theo i)
    am: List[np.ndarray]              # hoán vị mẫu chưa quan sát từng người (độ dài <= tối đa)
    kich_thuoc_ho: int                # số công thức hợp lệ trong "bể" (chung toàn mốc)
    seed: int


def tao_ung_vien_danh_gia(bc: BoiCanh, muc_tieu: dict, so_toi_da: int, seed: int,
                          ma_moc: int = 0) -> UngVien:
    gt_df = muc_tieu["gt"].sort_values(["u", "i"])
    be = bc.ung_vien_hop_le()                             # đã đăng tại mốc, đã sắp tăng theo i
    nguoi, gt, am = [], [], []
    for u, nhom in gt_df.groupby("u", sort=True):
        g = nhom["i"].to_numpy(dtype=np.int64)
        loai = np.union1d(bc.da_tuong_tac(u), g)
        khoa = bam(np.full(len(be), u, dtype=np.int64), be, int(seed) * 1_000_003 + int(ma_moc))
        khoa[np.isin(be, loai)] = np.inf
        m = int(min(so_toi_da, np.isfinite(khoa).sum()))
        if m > 0:
            idx = np.argpartition(khoa, m - 1)[:m]
            mau = be[idx[np.argsort(khoa[idx], kind="stable")]]      # tiền tố ổn định => tập lồng nhau
        else:
            mau = np.empty(0, dtype=np.int64)
        nguoi.append(u); gt.append(g); am.append(mau.astype(np.int64))
    return UngVien(np.array(nguoi, dtype=np.int64), gt, am, len(be), seed)


# ---------------------------------------------------------------- mẫu âm huấn luyện
class _LayMau:
    """Bộ lấy mẫu cho một mốc: dựng sẵn CDF phổ biến và điểm SVD cho 'hard negative'."""

    def __init__(self, bc: BoiCanh, ch: CauHinh):
        self.bc, self.ch = bc, ch
        self.be = bc.ung_vien_hop_le()
        w = (bc.so_duong_i[self.be] + 1.0) ** 0.75
        self.cdf = np.cumsum(w) / w.sum()
        self.co_svd = bc.svd_u.shape[1] > 1

    def ngau_nhien(self, rng, n, loai):
        out = np.empty(0, dtype=np.int64)
        for _ in range(8):
            if len(out) >= n:
                break
            them = self.be[rng.integers(0, len(self.be), size=2 * (n - len(out)) + 8)]
            them = them[~np.isin(them, loai)]
            out = np.unique(np.r_[out, them])
        return rng.permutation(out)[:n]

    def pho_bien(self, rng, n, loai):
        out = np.empty(0, dtype=np.int64)
        for _ in range(8):
            if len(out) >= n:
                break
            vt = np.searchsorted(self.cdf, rng.random(2 * (n - len(out)) + 8))
            them = self.be[np.minimum(vt, len(self.be) - 1)]
            them = them[~np.isin(them, loai)]
            out = np.unique(np.r_[out, them])
        return rng.permutation(out)[:n]

    def kho_cho_nhom(self, nguoi, loai_theo_nguoi):
        """Top-K theo điểm SVD (chưa quan sát) cho từng người; xử lý theo khối để tiết kiệm bộ nhớ."""
        K = self.ch.K_ung_vien_kho
        kq = {}
        if not self.co_svd:
            return kq
        vi = self.bc.svd_i[self.be].T
        for a in range(0, len(nguoi), 128):
            blk = nguoi[a:a + 128]
            diem = self.bc.svd_u[blk] @ vi
            for r, u in enumerate(blk):
                if not np.any(self.bc.svd_u[u]):
                    continue                                   # chưa có lịch sử -> dùng phổ biến dự phòng
                d = diem[r]
                d[np.isin(self.be, loai_theo_nguoi[u])] = -np.inf
                top = np.argpartition(-d, min(K, len(d) - 1))[:K]
                kq[u] = self.be[top[np.isfinite(d[top])]]
        return kq


def lay_mau_huan_luyen(bc: BoiCanh, muc_tieu: dict, chien_luoc: str, ty_le: Optional[int],
                       ch: CauHinh, seed: int, ma_moc: int, nguoi_duoc_chon: Optional[np.ndarray] = None,
                       che_do_nhan: Optional[str] = None) -> pd.DataFrame:
    """Tạo bảng (ma_moc, u, i, nhan, la_duong, loai_mau) cho một mốc huấn luyện.

    ``ty_le`` = số mẫu âm trên mỗi mẫu dương (1,5,10,20); ``None`` = cấu hình cũ
    (``so_am_co_dinh_cu`` mẫu âm cố định mỗi nhóm, bất kể số mẫu dương).
    """
    assert chien_luoc in CHIEN_LUOC, chien_luoc
    che_do_nhan = che_do_nhan or ch.che_do_nhan
    assert che_do_nhan in ("nhi_phan", "phan_bac", "tin_cay"), che_do_nhan
    gt = muc_tieu["gt"].sort_values(["u", "i"])
    qs = muc_tieu["quan_sat_khac"]
    if nguoi_duoc_chon is not None:
        gt = gt[gt["u"].isin(nguoi_duoc_chon)]
        qs = qs[qs["u"].isin(nguoi_duoc_chon)]
    ls = _LayMau(bc, ch)
    qs_theo = {u: n["i"].to_numpy(np.int64) for u, n in qs.groupby("u")}
    nhom_gt = {u: n for u, n in gt.groupby("u")}
    loai_theo = {u: np.union1d(bc.da_tuong_tac(u), n["i"].to_numpy(np.int64)) for u, n in nhom_gt.items()}
    kho = ls.kho_cho_nhom(np.array(list(nhom_gt)), loai_theo) if (chien_luoc in ("kho", "hon_hop") and nhom_gt) else {}
    hang_u, hang_i, hang_nhan, hang_loai = [], [], [], []
    for u, n in nhom_gt.items():
        rng = _rng(seed, ma_moc, u, 17)
        if len(n) > ch.so_duong_toi_da_moi_nguoi:
            n = n.iloc[np.sort(rng.choice(len(n), ch.so_duong_toi_da_moi_nguoi, replace=False))]
        loai = loai_theo[u]
        so_am = ch.so_am_co_dinh_cu if ty_le is None else ty_le * len(n)
        am_i, am_loai = [], []
        if chien_luoc == "ngau_nhien":
            am_i = ls.ngau_nhien(rng, so_am, loai); am_loai = ["ngau_nhien"] * len(am_i)
        elif chien_luoc == "pho_bien":
            am_i = ls.pho_bien(rng, so_am, loai); am_loai = ["pho_bien"] * len(am_i)
        elif chien_luoc == "quan_sat":
            q = rng.permutation(qs_theo.get(u, np.empty(0, np.int64)))[:so_am]
            am_i, am_loai = q, ["quan_sat"] * len(q)
        elif chien_luoc == "kho":
            k = kho.get(u, np.empty(0, np.int64))
            if len(k) == 0:                                   # người dùng không có hồ sơ SVD: dùng phổ biến
                am_i = ls.pho_bien(rng, so_am, loai); am_loai = ["pho_bien(du_phong)"] * len(am_i)
            else:
                am_i = rng.permutation(k)[:so_am]; am_loai = ["kho"] * len(am_i)
        else:                                                 # hỗn hợp
            q = rng.permutation(qs_theo.get(u, np.empty(0, np.int64)))[:so_am]
            con = so_am - len(q)
            n_ng, n_pb = int(np.ceil(con * 0.5)), int(np.floor(con * 0.25))
            n_kho = con - n_ng - n_pb
            ds = [(q, "quan_sat")]
            ds.append((ls.ngau_nhien(rng, n_ng, np.union1d(loai, q)), "ngau_nhien"))
            ds.append((ls.pho_bien(rng, n_pb, np.union1d(loai, q)), "pho_bien"))
            k = kho.get(u, np.empty(0, np.int64)); k = k[~np.isin(k, q)]
            ds.append((rng.permutation(k)[:n_kho], "kho"))
            am_i = np.concatenate([d for d, _ in ds]) if ds else np.empty(0, np.int64)
            am_loai = [t for d, t in ds for _ in range(len(d))]
            am_i, idx = np.unique(am_i, return_index=True)
            am_loai = [am_loai[j] for j in idx]
        hang_u += [u] * len(n); hang_i += list(n["i"]); hang_loai += ["duong"] * len(n)
        hang_nhan += list(n["nhan_lien_quan"] if che_do_nhan == "phan_bac" else np.ones(len(n), int))
        hang_u += [u] * len(am_i); hang_i += list(am_i); hang_loai += list(am_loai); hang_nhan += [0] * len(am_i)
    df = pd.DataFrame({"ma_moc": ma_moc, "u": np.array(hang_u, dtype=np.int64),
                       "i": np.array(hang_i, dtype=np.int64), "nhan": np.array(hang_nhan, dtype=np.int8),
                       "loai_mau": hang_loai})
    df["la_duong"] = (df["loai_mau"] == "duong")
    # trọng số mẫu: chỉ khác 1 khi che_do_nhan == "tin_cay"; âm THẬT (quan_sat) = 1, âm GIẢ ĐỊNH nhẹ hơn
    df["trong_so"] = 1.0
    if che_do_nhan == "tin_cay":
        df.loc[(~df["la_duong"]) & (df["loai_mau"] != "quan_sat"), "trong_so"] = ch.trong_so_am_gia_dinh
    # không để trùng cặp (một mẫu âm trùng mẫu dương bị bỏ)
    df = df.sort_values(["u", "la_duong"], ascending=[True, False]).drop_duplicates(["u", "i"], keep="first")
    return df.sort_values(["u", "i"]).reset_index(drop=True)
