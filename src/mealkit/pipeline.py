"""Điều phối thực nghiệm. Notebook chỉ gọi các phương thức của ``ThucNghiem``.

Quy ước: ``tap`` ∈ {"validation", "test"}. Validation dùng để CHỌN (chiến lược âm, siêu tham số,
số vòng); Test chỉ dùng để kiểm chứng cấu hình đã chọn. ``seed_hl`` điều khiển huấn luyện/lấy mẫu âm,
``seed_uv`` điều khiển việc lấy mẫu tập ứng viên đánh giá (hai nguồn ngẫu nhiên tách biệt).
"""
from __future__ import annotations

import time
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from . import data as D
from . import evaluation as E
from . import features as F
from . import models as MD
from . import negatives as N
from . import stats as S
from .config import CauHinh
from .io_utils import BoNho, LOG, luu_csv_an_toan

MODULE_DU_LIEU = ["config", "data"]
CAC_CAU_HINH_ABLATION = {
    "A0": ("Full Model", list(F.NHOM_DAC_TRUNG)),
    "A1": ("Bỏ đặc trưng phổ biến", [g for g in F.NHOM_DAC_TRUNG if g != "pho_bien"]),
    "A2": ("Bỏ đặc trưng lịch sử người dùng", [g for g in F.NHOM_DAC_TRUNG if g != "lich_su_nguoi_dung"]),
    "A3": ("Bỏ đặc trưng nguyên liệu/TF-IDF", [g for g in F.NHOM_DAC_TRUNG if g != "tf_idf_nguyen_lieu"]),
    "A4": ("Bỏ đặc trưng thời gian nấu", [g for g in F.NHOM_DAC_TRUNG if g != "thoi_gian_nau"]),
    "A5": ("Bỏ đặc trưng dinh dưỡng", [g for g in F.NHOM_DAC_TRUNG if g != "dinh_duong"]),
    "A6": ("Bỏ đặc trưng liên quan độ tin cậy", [g for g in F.NHOM_DAC_TRUNG if g != "tin_cay"]),
    "A7": ("Chỉ đặc trưng phổ biến", ["pho_bien"]),
}


class ThucNghiem:
    def __init__(self, ch: CauHinh):
        self.ch = ch
        ch.tao_thu_muc()
        self.bn = BoNho(ch.thu_muc_ra / "cache")
        self._bc: Dict[tuple, F.BoiCanh] = {}
        self._gd: Dict[tuple, dict] = {}
        self._uv: Dict[tuple, N.UngVien] = {}
        self._tap_hl: Dict[tuple, tuple] = {}
        self._tap_val: Dict[tuple, tuple] = {}
        self.bao_cao: Dict[str, pd.DataFrame] = {}
        self._chuan_bi_du_lieu()

    # ------------------------------------------------------------------ dữ liệu
    def _chuan_bi_du_lieu(self):
        ch = self.ch
        tep = [ch.thu_muc_nguon / "recipes.csv", ch.thu_muc_nguon / "reviews.csv"]
        tham_so = {k: v for k, v in ch.dict_tham_so().items() if k in (
            "che_do", "thoi_gian_phut", "so_nguyen_lieu", "ty_le_train", "ty_le_validation", "trong_so_tin_cay",
            "ty_le_nguoi_dung_quick", "so_cong_thuc_toi_da_quick", "seed_chinh")}

        def tinh():
            ct0, dg0 = D.doc_du_lieu_goc(ch)
            kt = D.kiem_toan_du_lieu_goc(ct0, dg0)
            ct, nk_ct = D.lam_sach_cong_thuc(ct0, ch)
            tt, nk_dg = D.lien_ket_danh_gia(dg0, ct)
            if ch.che_do == "QUICK":
                ct, tt = D.lay_mau_quick(ct, tt, ch)
            tt = D.gan_nhan(tt, ch)
            tt, ma_nd = D.gan_chi_so(tt, ct)
            cs, b_chia = D.chia_thoi_gian(tt, ch)
            return dict(ct=ct, tt=tt, ma_nd=ma_nd, cs=cs, kiem_toan=kt, nhat_ky_ct=nk_ct, nhat_ky_dg=nk_dg,
                        thong_ke_chia=b_chia, thong_ke_nhan=D.thong_ke_nhan(tt, ch))
        dl = self.bn.lay_hoac_tinh("du_lieu", tinh, tham_so, tep, [f"{m}" for m in MODULE_DU_LIEU])
        self.ct, self.tt, self.ma_nd, self.cs = dl["ct"], dl["tt"], dl["ma_nd"], dl["cs"]
        self.n_nguoi = len(self.ma_nd)
        for k in ("kiem_toan", "nhat_ky_ct", "nhat_ky_dg", "thong_ke_chia", "thong_ke_nhan"):
            self.bao_cao[k] = dl[k]
        LOG.info("Dữ liệu: %s công thức, %s người dùng, %s tương tác (%s)", f"{len(self.ct):,}",
                 f"{self.n_nguoi:,}", f"{len(self.tt):,}", ch.che_do)

    def luu_bao_cao(self, ten_tep: str, df: pd.DataFrame):
        p = luu_csv_an_toan(df, self.ch.thu_muc_bao_cao / ten_tep)
        self.bao_cao[ten_tep] = df
        return p

    # ------------------------------------------------------------------ giai đoạn, bối cảnh
    def giai_doan(self, tap: str, so_ngay: Optional[int] = None) -> dict:
        so_ngay = so_ngay or self.ch.cua_so_chinh
        k = (tap, so_ngay)
        if k not in self._gd:
            self._gd[k] = D.tao_giai_doan_danh_gia(self.cs, self.ct, tap, so_ngay)
        return self._gd[k]

    def muc_tieu_huan_luyen(self):
        if not hasattr(self, "_mt_hl"):
            self._mt_hl, self.bao_cao["thong_ke_ground_truth_huan_luyen"] = D.tao_muc_tieu_huan_luyen(
                self.cs.train, self.ct, self.ch)
        return self._mt_hl

    def bien_doi_B(self) -> F.BienDoi:
        if not hasattr(self, "_bdB"):
            moc0 = self.muc_tieu_huan_luyen()[0]["moc"]
            nd = D.ngay_dang_np(self.ct)
            ma = np.flatnonzero(nd <= np.datetime64(moc0.tz_convert("UTC").tz_localize(None)))
            self._bdB = F.BienDoi(self.ct, ma, self.ch, moc0)
        return self._bdB

    def boi_canh(self, tap: str, che_do: Optional[str] = None, seed: Optional[int] = None) -> F.BoiCanh:
        che_do = che_do or self.ch.che_do_dac_trung
        seed = self.ch.seed_chinh if seed is None else seed
        k = (tap, che_do, seed)
        if k not in self._bc:
            gd = self.giai_doan(tap)
            self._bc[k] = F.BoiCanh(self.ct, gd["lich_su"], gd["moc"], self.n_nguoi, self.ch,
                                    bien_doi_co_dinh=self.bien_doi_B() if che_do == "B" else None,
                                    che_do=che_do, seed=seed)
        return self._bc[k]

    def ung_vien(self, tap: str, so_ngay: Optional[int], seed_uv: int, n_toi_da: Optional[int] = None) -> N.UngVien:
        so_ngay = so_ngay or self.ch.cua_so_chinh
        n_toi_da = n_toi_da or max(self.ch.cac_kich_thuoc_ung_vien)
        k = (tap, so_ngay, seed_uv, n_toi_da)
        if k not in self._uv:
            self._uv[k] = N.tao_ung_vien_danh_gia(self.boi_canh(tap), self.giai_doan(tap, so_ngay), n_toi_da,
                                                  seed_uv, ma_moc=0 if tap == "validation" else 1)
        return self._uv[k]

    # ------------------------------------------------------------------ đánh giá
    def cham_diem(self, mo_hinh, tap: str, so_ngay: Optional[int] = None, seed_uv: Optional[int] = None,
                  n_am_toi_da: Optional[int] = None, che_do_dac_trung: Optional[str] = None) -> E.DiemUngVien:
        seed_uv = self.ch.seed_chinh if seed_uv is None else seed_uv
        n_am_toi_da = n_am_toi_da or self.ch.so_ung_vien_chinh
        uv = self.ung_vien(tap, so_ngay, seed_uv, max(n_am_toi_da, self.ch.so_ung_vien_chinh))
        return E.cham_diem_ung_vien(mo_hinh, self.boi_canh(tap, che_do_dac_trung), uv, n_am_toi_da)

    def danh_gia(self, mo_hinh, tap: str = "test", so_ngay: Optional[int] = None, n_am: Optional[int] = None,
                 seed_uv: Optional[int] = None, che_do_dac_trung: Optional[str] = None
                 ) -> Tuple[pd.DataFrame, dict, E.DiemUngVien]:
        n_am = n_am or self.ch.so_ung_vien_chinh
        d = self.cham_diem(mo_hinh, tap, so_ngay, seed_uv, n_am, che_do_dac_trung)
        bang, tong = E.tinh_chi_so(d, n_am, self.ch.cac_k, self.boi_canh(tap, che_do_dac_trung))
        tong["thoi_gian_cham_diem_giay"] = d.thoi_gian_cham_giay
        return bang, tong, d

    def danh_gia_full(self, mo_hinh, tap: str = "test", so_ngay: Optional[int] = None,
                      nguoi_chon: Optional[np.ndarray] = None, che_do_dac_trung: Optional[str] = None):
        return E.danh_gia_full_ranking(mo_hinh, self.boi_canh(tap, che_do_dac_trung), self.giai_doan(tap, so_ngay), self.ch.cac_k,
                                       nguoi_chon, self.ch.so_phan_tu_moi_khoi)

    # ------------------------------------------------------------------ baseline
    def tao_co_so(self, tap: str, seed_hl: Optional[int] = None,
                  tham_so_bpr: Optional[dict] = None, tham_so_als: Optional[dict] = None) -> Dict[str, MD.MoHinh]:
        seed_hl = self.ch.seed_chinh if seed_hl is None else seed_hl
        bc = self.boi_canh(tap)
        tb, ta = dict(tham_so_bpr or {}), dict(tham_so_als or {})
        bpr = MD.BPRMF(seed=seed_hl, **tb).fit(bc)
        als = MD.ALSImplicit(seed=seed_hl, **ta).fit(bc)
        return {"Random": MD.NgauNhien(seed_hl), "Most Popular": MD.PhoBienNhat(),
                "Content-Based TF-IDF": MD.NoiDungTFIDF(), "BPR-MF": bpr, "ALS (implicit)": als}

    def tim_tham_so_co_so(self, seed_hl: Optional[int] = None) -> Tuple[dict, dict, pd.DataFrame]:
        """Chọn siêu tham số BPR/ALS trên Validation (lưới nhỏ, NDCG@10 mẫu 999)."""
        seed_hl = self.ch.seed_chinh if seed_hl is None else seed_hl
        bc = self.boi_canh("validation"); hang = []
        luoi_bpr = [dict(so_chieu=k, toc_do=lr, chuan_hoa=rg) for k in (16, 32) for lr in (0.02, 0.05) for rg in (0.01, 0.05)]
        luoi_als = [dict(so_chieu=k, chuan_hoa=rg, alpha=al) for k in (16, 32) for rg in (0.05, 0.5) for al in (10.0, 40.0)]
        if self.ch.che_do == "QUICK":
            luoi_bpr, luoi_als = luoi_bpr[:2], luoi_als[:2]
        tot = {}
        for ten, lop, luoi in (("BPR-MF", MD.BPRMF, luoi_bpr), ("ALS (implicit)", MD.ALSImplicit, luoi_als)):
            tot_ndcg, tot_ts = -1.0, None
            for ts in luoi:
                m = lop(seed=seed_hl, **ts).fit(bc)
                _, tong, _ = self.danh_gia(m, "validation")
                hang.append({"mo_hinh": ten, **ts, "NDCG@10_validation": tong["NDCG@10"],
                             "thoi_gian_fit_giay": m.thoi_gian_huan_luyen_giay})
                if tong["NDCG@10"] > tot_ndcg:
                    tot_ndcg, tot_ts = tong["NDCG@10"], ts
            tot[ten] = tot_ts
        return tot["BPR-MF"], tot["ALS (implicit)"], pd.DataFrame(hang)

    # ------------------------------------------------------------------ huấn luyện LightGBM
    def tap_huan_luyen(self, chien_luoc: str, ty_le: Optional[int], seed_hl: int,
                       che_do_dac_trung: Optional[str] = None, che_do_nhan: Optional[str] = None) -> tuple:
        """(X, y, kích thước nhóm, bảng thống kê, trọng số mẫu). Chỉ dùng tương tác trong Train."""
        che_do = che_do_dac_trung or self.ch.che_do_dac_trung
        che_do_nhan = che_do_nhan or self.ch.che_do_nhan
        k = (chien_luoc, ty_le, seed_hl, che_do, che_do_nhan)
        if k in self._tap_hl:
            return self._tap_hl[k]
        ds_mt = self.muc_tieu_huan_luyen()
        train = self.cs.train
        X_ds, y_ds, g_ds, tk, w_ds = [], [], [], [], []
        for m in ds_mt:
            ls = train.loc[train["ngay_danh_gia"] < m["moc"]]
            if m["gt"].empty:
                continue
            bc = F.BoiCanh(self.ct, ls, m["moc"], self.n_nguoi, self.ch,
                           bien_doi_co_dinh=self.bien_doi_B() if che_do == "B" else None,
                           che_do=che_do, seed=seed_hl)
            nguoi = np.unique(m["gt"]["u"].to_numpy())
            if self.ch.so_nguoi_huan_luyen_moi_moc and len(nguoi) > self.ch.so_nguoi_huan_luyen_moi_moc:
                nguoi = np.sort(np.random.default_rng([seed_hl, m["ma_moc"], 5]).choice(
                    nguoi, self.ch.so_nguoi_huan_luyen_moi_moc, replace=False))
            df = N.lay_mau_huan_luyen(bc, m, chien_luoc, ty_le, self.ch, seed_hl, m["ma_moc"], nguoi, che_do_nhan)
            # bỏ nhóm không có mẫu âm hoặc không có mẫu dương (không đóng góp gradient xếp hạng)
            co_am = df.groupby("u")["la_duong"].agg(lambda s: (~s).any())
            co_duong = df.groupby("u")["la_duong"].any()
            hop_le = co_am[co_am & co_duong.reindex(co_am.index).fillna(False)].index
            df = df[df["u"].isin(hop_le)]
            if df.empty:
                continue
            X_ds.append(bc.dac_trung_cap(df["u"].to_numpy(), df["i"].to_numpy()))
            y_ds.append(df["nhan"].to_numpy()); w_ds.append(df["trong_so"].to_numpy()); g_ds.append(df.groupby("u", sort=True).size().to_numpy())
            tk.append({"ma_moc": m["ma_moc"], "so_nhom": len(hop_le), "so_duong": int(df["la_duong"].sum()),
                       "so_am": int((~df["la_duong"]).sum())})
        assert X_ds, "Không tạo được mẫu huấn luyện (dữ liệu quá ít?)"
        out = (np.vstack(X_ds), np.concatenate(y_ds), np.concatenate(g_ds), pd.DataFrame(tk), np.concatenate(w_ds))
        self._tap_hl[k] = out
        return out

    def tap_validation(self, seed_uv: int, che_do_dac_trung: Optional[str] = None) -> tuple:
        k = (seed_uv, che_do_dac_trung or self.ch.che_do_dac_trung)
        if k in self._tap_val:
            return self._tap_val[k]
        bc = self.boi_canh("validation", che_do_dac_trung)
        uv = self.ung_vien("validation", None, seed_uv, self.ch.so_ung_vien_chinh)
        u_ds, i_ds, y_ds, g_ds = [], [], [], []
        for u, g, a in zip(uv.nguoi, uv.gt, uv.am):
            it = np.concatenate([g, a[:self.ch.so_ung_vien_chinh]])
            y = np.concatenate([np.ones(len(g), np.int8), np.zeros(len(it) - len(g), np.int8)])
            o = np.argsort(it, kind="stable")
            u_ds.append(np.full(len(it), u, dtype=np.int64)); i_ds.append(it[o]); y_ds.append(y[o]); g_ds.append(len(it))
        X = bc.dac_trung_cap(np.concatenate(u_ds), np.concatenate(i_ds))
        out = (X, np.concatenate(y_ds), np.array(g_ds))
        self._tap_val[k] = out
        return out

    def huan_luyen_lgbm(self, chien_luoc: str = "hon_hop", ty_le="mac_dinh", seed_hl: Optional[int] = None,
                        tham_so: Optional[dict] = None, nhom_giu: Optional[Sequence[str]] = None,
                        seed_uv: Optional[int] = None, che_do_dac_trung: Optional[str] = None,
                        ten: Optional[str] = None, che_do_nhan: Optional[str] = None) -> MD.LightGBMXepHang:
        seed_hl = self.ch.seed_chinh if seed_hl is None else seed_hl
        seed_uv = self.ch.seed_chinh if seed_uv is None else seed_uv
        if isinstance(ty_le, str) and ty_le == "mac_dinh":
            ty_le = self.ch.ty_le_am_chinh                # ty_le=None nghĩa là cấu hình cũ (99 mẫu âm cố định)
        X, y, g, _, w = self.tap_huan_luyen(chien_luoc, ty_le, seed_hl, che_do_dac_trung, che_do_nhan)
        Xv, yv, gv = self.tap_validation(seed_uv, che_do_dac_trung)
        cot = F.chi_so_nhom(nhom_giu) if nhom_giu is not None else None
        kq = MD.huan_luyen_lightgbm(X, y, g, Xv, yv, gv, tham_so or {}, seed_hl, self.ch, cot, trong_so=w)
        return MD.LightGBMXepHang(kq, ten)

    def tim_tham_so_lgbm(self, chien_luoc: str = "hon_hop", ty_le="mac_dinh",
                         seed_hl: Optional[int] = None, che_do_nhan: Optional[str] = None) -> Tuple[MD.LightGBMXepHang, pd.DataFrame]:
        """Random search trên Validation (NDCG@10, ứng viên 999). Test không được dùng ở đây."""
        seed_hl = self.ch.seed_chinh if seed_hl is None else seed_hl
        rng = np.random.default_rng(seed_hl)
        ds = MD.lay_mau_sieu_tham_so(rng, self.ch.so_lan_thu_tham_so)
        hang, tot, mh_tot = [], -1.0, None
        for k, ts in enumerate(ds):
            mh = self.huan_luyen_lgbm(chien_luoc, ty_le, seed_hl, ts, che_do_nhan=che_do_nhan)
            _, tong, _ = self.danh_gia(mh, "validation")
            hang.append({"lan_thu": k, **mh.kq.tham_so, "so_vong_tot_nhat": mh.kq.so_vong_tot_nhat,
                         "ndcg10_early_stopping": mh.kq.ndcg10_validation,
                         "NDCG@10_validation": tong["NDCG@10"], "thoi_gian_giay": mh.kq.thoi_gian_huan_luyen_giay})
            LOG.info("Thử %d/%d: NDCG@10 validation = %.4f", k + 1, len(ds), tong["NDCG@10"])
            if tong["NDCG@10"] > tot:
                tot, mh_tot = tong["NDCG@10"], mh
        bang = pd.DataFrame(hang); bang["duoc_chon"] = bang["NDCG@10_validation"] == tot
        return mh_tot, bang
