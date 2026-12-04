"""Đọc, làm sạch, liên kết, gán nhãn, chia thời gian và tạo Ground Truth.

Quy ước chỉ mục: ``cong_thuc`` luôn được sắp theo ``ma_cong_thuc`` và cột ``i`` của
bảng tương tác chính là số thứ tự dòng trong ``cong_thuc``; cột ``u`` là chỉ số
người dùng trong mảng ``ma_nguoi_dung_goc``. Mọi module khác dùng ``u``, ``i``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from .config import CauHinh
from .io_utils import LOG

COT_DINH_DUONG = ["calo_log", "chat_beo", "chat_beo_bao_hoa", "cholesterol",
                  "natri", "carbohydrate", "chat_xo", "duong", "protein"]

_DOI_TEN_CONG_THUC = {
    "RecipeId": "ma_cong_thuc", "TotalTime": "tong_thoi_gian",
    "DatePublished": "ngay_dang", "RecipeIngredientParts": "nguyen_lieu",
    "Calories": "calo", "FatContent": "chat_beo",
    "SaturatedFatContent": "chat_beo_bao_hoa", "CholesterolContent": "cholesterol",
    "SodiumContent": "natri", "CarbohydrateContent": "carbohydrate",
    "FiberContent": "chat_xo", "SugarContent": "duong", "ProteinContent": "protein",
}
_DOI_TEN_DANH_GIA = {
    "ReviewId": "ma_danh_gia", "RecipeId": "ma_cong_thuc", "AuthorId": "ma_nguoi_dung",
    "Rating": "diem_danh_gia", "DateSubmitted": "ngay_danh_gia",
    "DateModified": "ngay_chinh_sua",
}


# ---------------------------------------------------------------- đọc dữ liệu
def doc_du_lieu_goc(ch: CauHinh) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Đọc recipes.csv và reviews.csv (chỉ các cột cần), đổi tên cột sang tiếng Việt.
    Không ghi gì lên dữ liệu gốc."""
    p_ct = ch.thu_muc_nguon / "recipes.csv"
    p_dg = ch.thu_muc_nguon / "reviews.csv"
    assert p_ct.exists(), f"Không thấy {p_ct}"
    assert p_dg.exists(), f"Không thấy {p_dg}"
    ct = pd.read_csv(p_ct, usecols=list(_DOI_TEN_CONG_THUC), low_memory=False)
    dg = pd.read_csv(p_dg, usecols=list(_DOI_TEN_DANH_GIA), low_memory=False)
    ct = ct.rename(columns=_DOI_TEN_CONG_THUC)
    dg = dg.rename(columns=_DOI_TEN_DANH_GIA)
    LOG.info("Đã đọc %s công thức, %s đánh giá", f"{len(ct):,}", f"{len(dg):,}")
    return ct, dg


_RE_ISO = re.compile(r"^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$")
_RE_NGUYEN_LIEU = re.compile(r'"((?:\\.|[^"\\])*)"')


def chuyen_thoi_gian_phut(s: pd.Series) -> pd.Series:
    """ISO 8601 (PT1H30M) -> phút. Chuỗi không hợp lệ hoặc rỗng -> NaN."""
    txt = s.astype("string").str.strip().str.upper()
    m = txt.str.extract(_RE_ISO)
    m = m.apply(pd.to_numeric, errors="coerce")
    co_gia_tri = m.notna().any(axis=1) & txt.str.fullmatch(_RE_ISO.pattern).fillna(False)
    phut = (m[0].fillna(0) * 1440 + m[1].fillna(0) * 60 + m[2].fillna(0) + m[3].fillna(0) / 60)
    return phut.where(co_gia_tri).astype("float64")


def tach_nguyen_lieu(value) -> List[str]:
    if value is None or (isinstance(value, float) and np.isnan(value)) or pd.isna(value):
        return []
    text = str(value).strip()
    if not (text.startswith("c(") and text.endswith(")")):
        return []
    return [x.strip().lower() for x in _RE_NGUYEN_LIEU.findall(text) if x.strip()]


# ---------------------------------------------------------------- kiểm toán dữ liệu gốc
def kiem_toan_du_lieu_goc(ct_goc: pd.DataFrame, dg_goc: pd.DataFrame) -> pd.DataFrame:
    """Bảng kiểm tra chất lượng dữ liệu gốc (mục 4.1). Chỉ đọc, không sửa dữ liệu."""
    h = []

    def ghi(nhom, kiem_tra, gia_tri, ghi_chu=""):
        h.append({"nhom": nhom, "kiem_tra": kiem_tra, "gia_tri": gia_tri, "ghi_chu": ghi_chu})

    ghi("cong_thuc", "so_dong", len(ct_goc))
    ghi("cong_thuc", "ma_cong_thuc_trung", int(ct_goc["ma_cong_thuc"].duplicated().sum()))
    ghi("cong_thuc", "ma_cong_thuc_thieu", int(ct_goc["ma_cong_thuc"].isna().sum()))
    ngay = pd.to_datetime(ct_goc["ngay_dang"], errors="coerce", utc=True)
    ghi("cong_thuc", "ngay_dang_khong_hop_le", int(ngay.isna().sum()))
    for c in ["tong_thoi_gian", "nguyen_lieu", "calo"]:
        ghi("cong_thuc", f"thieu_{c}", int(ct_goc[c].isna().sum()))
    ghi("danh_gia", "so_dong", len(dg_goc))
    ghi("danh_gia", "ma_danh_gia_trung", int(dg_goc["ma_danh_gia"].duplicated().sum()))
    nd = pd.to_numeric(dg_goc["ma_nguoi_dung"], errors="coerce")
    ghi("danh_gia", "ma_nguoi_dung_khong_hop_le", int((nd.isna() | (nd <= 0)).sum()))
    ct_id = pd.to_numeric(dg_goc["ma_cong_thuc"], errors="coerce")
    ghi("danh_gia", "ma_cong_thuc_khong_hop_le", int(ct_id.isna().sum()))
    ghi("danh_gia", "ma_cong_thuc_khong_co_trong_recipes",
        int((~ct_id.isin(ct_goc["ma_cong_thuc"])).sum()))
    r = pd.to_numeric(dg_goc["diem_danh_gia"], errors="coerce")
    ghi("danh_gia", "diem_ngoai_0_5_hoac_thieu", int((~r.isin([0, 1, 2, 3, 4, 5])).sum()))
    for v in range(0, 6):
        ghi("danh_gia", f"so_danh_gia_diem_{v}", int((r == v).sum()))
    ghi("danh_gia", "ghi_chu_diem_0",
        0, "Diem 0 khong duoc xem la phan hoi tieu cuc; gan nhan 'khong_xac_dinh'")
    ngay_dg = pd.to_datetime(dg_goc["ngay_danh_gia"], errors="coerce", utc=True)
    ngay_sua = pd.to_datetime(dg_goc["ngay_chinh_sua"], errors="coerce", utc=True)
    ghi("danh_gia", "ngay_danh_gia_khong_hop_le", int(ngay_dg.isna().sum()))
    ghi("danh_gia", "ngay_chinh_sua_truoc_ngay_danh_gia", int((ngay_sua < ngay_dg).sum()))
    ghi("danh_gia", "chinh_sua_sau_hon_1_ngay", int(((ngay_sua - ngay_dg) > pd.Timedelta(days=1)).sum()),
        "Diem co the da duoc sua sau thoi diem nop; dung ngay_danh_gia lam moc thoi gian")
    return pd.DataFrame(h)


# ---------------------------------------------------------------- làm sạch công thức
def lam_sach_cong_thuc(ct_goc: pd.DataFrame, ch: CauHinh) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Lọc công thức Meal-kit. Điều kiện chỉ dựa vào thuộc tính của chính công thức
    (không dùng thống kê toàn bộ dữ liệu nên không gây rò rỉ thời gian).
    Trả về (cong_thuc_sach đã sắp theo mã, bảng nhật ký lọc)."""
    ct = ct_goc.copy()
    n0 = len(ct)
    ct = ct.dropna(subset=["ma_cong_thuc"])
    ct["ma_cong_thuc"] = ct["ma_cong_thuc"].astype("int64")
    ct = ct.drop_duplicates("ma_cong_thuc", keep="first")
    ct["ngay_dang"] = pd.to_datetime(ct["ngay_dang"], errors="coerce", utc=True)
    ct["tong_thoi_gian_phut"] = chuyen_thoi_gian_phut(ct["tong_thoi_gian"])
    ct["danh_sach_nguyen_lieu"] = ct["nguyen_lieu"].map(tach_nguyen_lieu)
    ct["so_nguyen_lieu"] = ct["danh_sach_nguyen_lieu"].map(len)

    dk = {
        "ngay_dang_hop_le": ct["ngay_dang"].notna(),
        "thoi_gian": ct["tong_thoi_gian_phut"].between(*ch.thoi_gian_phut),
        "nguyen_lieu": ct["so_nguyen_lieu"].between(*ch.so_nguyen_lieu),
        "calo_duong": ct["calo"].gt(0),
    }
    nhat_ky = [{"buoc": "ban_dau", "so_cong_thuc": n0}]
    for ten, m in dk.items():
        nhat_ky.append({"buoc": f"dat_{ten}", "so_cong_thuc": int(m.sum())})
    tat_ca = np.logical_and.reduce(list(dk.values()))
    ct = ct.loc[tat_ca].copy()
    # dinh dưỡng phải hữu hạn và không âm
    ct["calo_log"] = np.log1p(ct["calo"].astype("float64"))
    cot_dd = COT_DINH_DUONG
    ok = np.isfinite(ct[cot_dd].astype("float64")).all(axis=1) & (ct[cot_dd] >= 0).all(axis=1)
    nhat_ky.append({"buoc": "bi_loai_vi_dinh_duong_khong_hop_le", "so_cong_thuc": int((~ok).sum())})
    ct = ct.loc[ok].copy()
    ct["nguyen_lieu_text"] = ct["danh_sach_nguyen_lieu"].map(" ".join)
    ct = ct[["ma_cong_thuc", "ngay_dang", "tong_thoi_gian_phut", "so_nguyen_lieu",
             "nguyen_lieu_text"] + ["calo"] + cot_dd]
    ct = ct.sort_values("ma_cong_thuc").reset_index(drop=True)
    assert ct["ma_cong_thuc"].is_unique
    nhat_ky.append({"buoc": "cong_thuc_sach", "so_cong_thuc": len(ct)})
    return ct, pd.DataFrame(nhat_ky)


# ---------------------------------------------------------------- liên kết đánh giá
def lien_ket_danh_gia(dg_goc: pd.DataFrame, ct: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Liên kết đánh giá với công thức sạch và kiểm tra thời gian.
    Trả về (tuong_tac, nhật ký). Mỗi cặp (người dùng, công thức) chỉ giữ tương tác sớm nhất."""
    nk = []
    d = dg_goc.copy()
    nk.append({"buoc": "ban_dau", "so_danh_gia": len(d)})
    d["ma_nguoi_dung"] = pd.to_numeric(d["ma_nguoi_dung"], errors="coerce")
    d["ma_cong_thuc"] = pd.to_numeric(d["ma_cong_thuc"], errors="coerce")
    d["diem_danh_gia"] = pd.to_numeric(d["diem_danh_gia"], errors="coerce")
    hop_le = (d["ma_nguoi_dung"].notna() & (d["ma_nguoi_dung"] > 0) & d["ma_cong_thuc"].notna()
              & d["diem_danh_gia"].isin([0, 1, 2, 3, 4, 5]))
    nk.append({"buoc": "loai_ma_hoac_diem_khong_hop_le", "so_danh_gia": int((~hop_le).sum())})
    d = d.loc[hop_le].copy()
    d["ma_nguoi_dung"] = d["ma_nguoi_dung"].astype("int64")
    d["ma_cong_thuc"] = d["ma_cong_thuc"].astype("int64")
    d["diem_danh_gia"] = d["diem_danh_gia"].astype("int8")

    truoc = len(d)
    d = d.merge(ct[["ma_cong_thuc", "ngay_dang"]], on="ma_cong_thuc", how="inner", validate="many_to_one")
    nk.append({"buoc": "loai_vi_cong_thuc_khong_thuoc_danh_muc_sach", "so_danh_gia": truoc - len(d)})

    d["ngay_danh_gia"] = pd.to_datetime(d["ngay_danh_gia"], errors="coerce", utc=True)
    d["ngay_chinh_sua"] = pd.to_datetime(d["ngay_chinh_sua"], errors="coerce", utc=True)
    m_ngay = d["ngay_danh_gia"].notna()
    nk.append({"buoc": "loai_ngay_danh_gia_khong_hop_le", "so_danh_gia": int((~m_ngay).sum())})
    d = d.loc[m_ngay]
    truoc_dang = d["ngay_danh_gia"] < d["ngay_dang"]
    nk.append({"buoc": "loai_danh_gia_truoc_ngay_dang_cong_thuc", "so_danh_gia": int(truoc_dang.sum())})
    d = d.loc[~truoc_dang].copy()

    d = d.sort_values(["ngay_danh_gia", "ma_danh_gia"], kind="stable")
    trung = d.duplicated(["ma_nguoi_dung", "ma_cong_thuc"], keep="first")
    nk.append({"buoc": "loai_cap_nguoi_dung_cong_thuc_trung(giu_som_nhat)", "so_danh_gia": int(trung.sum())})
    d = d.loc[~trung].copy()
    assert d["ma_danh_gia"].is_unique
    nk.append({"buoc": "tuong_tac_hop_le", "so_danh_gia": len(d)})
    d = d.drop(columns=["ngay_dang"]).reset_index(drop=True)
    return d, pd.DataFrame(nk)


# ---------------------------------------------------------------- nhãn
LOAI_DUONG, LOAI_TRUNG_LAP, LOAI_AM, LOAI_KHONG_XAC_DINH = "duong", "trung_lap", "am", "khong_xac_dinh"


def gan_nhan(tt: pd.DataFrame, ch: CauHinh) -> pd.DataFrame:
    """Gán các trường nhãn (mục 4.3).

    - 5 -> duong, relevance 3 ; 4 -> duong, 2 ; 3 -> trung_lap, 1 ; 1-2 -> am, 0
    - 0 -> khong_xac_dinh (relevance -1): KHÔNG xem là phản hồi tiêu cực.
    - ``thich`` giữ nhãn nhị phân cũ (4-5 = 1; 1-3 = 0; 0 = NaN) để đối chiếu.
    - Công thức chưa tương tác (unobserved) không có dòng trong bảng này; khi dùng làm mẫu
      chúng mang relevance 0 *giả định*, không phải phản hồi tiêu cực đã xác nhận.
    """
    d = tt.copy()
    r = d["diem_danh_gia"].to_numpy()
    d["loai_phan_hoi"] = np.select([r >= 4, r == 3, (r >= 1) & (r <= 2)],
                                   [LOAI_DUONG, LOAI_TRUNG_LAP, LOAI_AM], LOAI_KHONG_XAC_DINH)
    d["nhan_lien_quan"] = np.select([r == 5, r == 4, r == 3, (r >= 1) & (r <= 2)],
                                    [3, 2, 1, 0], -1).astype("int8")
    d["da_quan_sat"] = np.int8(1)
    d["thich"] = np.select([r >= 4, (r >= 1) & (r <= 3)], [1.0, 0.0], np.nan)
    w = ch.trong_so_tin_cay
    d["trong_so_tin_cay"] = np.select(
        [d["loai_phan_hoi"] == LOAI_DUONG, d["loai_phan_hoi"] == LOAI_TRUNG_LAP,
         d["loai_phan_hoi"] == LOAI_AM],
        [w["duong"], w["trung_lap"], w["am"]], 0.0).astype("float32")
    return d


def thong_ke_nhan(tt: pd.DataFrame, ch: CauHinh) -> pd.DataFrame:
    g = (tt.groupby(["diem_danh_gia", "loai_phan_hoi", "nhan_lien_quan"]).size()
         .rename("so_tuong_tac").reset_index())
    g["ty_le_pct"] = (g["so_tuong_tac"] / g["so_tuong_tac"].sum() * 100).round(3)
    g["trong_so_tin_cay"] = g["loai_phan_hoi"].map({
        LOAI_DUONG: ch.trong_so_tin_cay["duong"], LOAI_TRUNG_LAP: ch.trong_so_tin_cay["trung_lap"],
        LOAI_AM: ch.trong_so_tin_cay["am"], LOAI_KHONG_XAC_DINH: 0.0})
    return g


def gan_chi_so(tt: pd.DataFrame, ct: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray]:
    """Thêm cột u (chỉ số người dùng) và i (số thứ tự dòng trong ``ct``)."""
    ma_nd = np.sort(tt["ma_nguoi_dung"].unique())
    d = tt.copy()
    d["u"] = np.searchsorted(ma_nd, d["ma_nguoi_dung"].to_numpy()).astype("int32")
    vi_tri = np.searchsorted(ct["ma_cong_thuc"].to_numpy(), d["ma_cong_thuc"].to_numpy())
    assert (ct["ma_cong_thuc"].to_numpy()[vi_tri] == d["ma_cong_thuc"].to_numpy()).all()
    d["i"] = vi_tri.astype("int32")
    return d, ma_nd


# ---------------------------------------------------------------- chia thời gian
@dataclass
class ChiaThoiGian:
    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame
    moc_validation: pd.Timestamp     # thời điểm bắt đầu Validation (= mốc dự đoán Validation)
    moc_test: pd.Timestamp           # thời điểm bắt đầu Test


def chia_thoi_gian(tt: pd.DataFrame, ch: CauHinh) -> Tuple[ChiaThoiGian, pd.DataFrame]:
    """Global Temporal Split 70/15/15 theo thứ tự thời gian; kiểm tra không chồng lấn."""
    s = tt.sort_values(["ngay_danh_gia", "ma_danh_gia"], kind="stable").reset_index(drop=True)
    n = len(s)
    vt = int(n * ch.ty_le_train)
    vv = int(n * (ch.ty_le_train + ch.ty_le_validation))
    moc_train = s.loc[vt, "ngay_danh_gia"]
    moc_val = s.loc[vv, "ngay_danh_gia"]
    tr = s.loc[s["ngay_danh_gia"] < moc_train].copy()
    va = s.loc[(s["ngay_danh_gia"] >= moc_train) & (s["ngay_danh_gia"] < moc_val)].copy()
    te = s.loc[s["ngay_danh_gia"] >= moc_val].copy()
    # kiểm tra bắt buộc
    assert len(tr) + len(va) + len(te) == n
    assert tr["ngay_danh_gia"].max() < va["ngay_danh_gia"].min()
    assert va["ngay_danh_gia"].max() < te["ngay_danh_gia"].min()
    assert not (set(tr["ma_danh_gia"]) & set(va["ma_danh_gia"]))
    assert not (set(va["ma_danh_gia"]) & set(te["ma_danh_gia"]))
    cs = ChiaThoiGian(tr, va, te, va["ngay_danh_gia"].min(), te["ngay_danh_gia"].min())
    bang = []
    for ten, df in (("Train", tr), ("Validation", va), ("Test", te)):
        bang.append({"tap": ten, "so_tuong_tac": len(df), "ty_le_pct": round(len(df) / n * 100, 2),
                     "so_nguoi_dung": df["ma_nguoi_dung"].nunique(),
                     "so_cong_thuc": df["ma_cong_thuc"].nunique(),
                     "so_tich_cuc": int((df["thich"] == 1).sum()),
                     "ngay_dau": df["ngay_danh_gia"].min(), "ngay_cuoi": df["ngay_danh_gia"].max()})
    return cs, pd.DataFrame(bang)


# ---------------------------------------------------------------- lấy mẫu QUICK
def lay_mau_quick(ct: pd.DataFrame, tt: pd.DataFrame, ch: CauHinh) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Chế độ QUICK: giữ một phần người dùng (chọn theo băm mã, không dựa vào kết quả mô hình)
    và các công thức mà họ đã đánh giá cộng một phần công thức ngẫu nhiên."""
    nd = tt["ma_nguoi_dung"].to_numpy().astype("uint64")
    giu = ((nd * np.uint64(2654435761)) % np.uint64(10_000)) < np.uint64(int(ch.ty_le_nguoi_dung_quick * 10_000))
    tt2 = tt.loc[giu].copy()
    rng = np.random.default_rng(ch.seed_chinh)
    co_tt = np.zeros(len(ct), dtype=bool)
    co_tt[np.searchsorted(ct["ma_cong_thuc"].to_numpy(), tt2["ma_cong_thuc"].unique())] = True
    them = max(0, ch.so_cong_thuc_toi_da_quick - int(co_tt.sum()))
    chua = np.flatnonzero(~co_tt)
    if them > 0 and len(chua) > 0:
        co_tt[rng.choice(chua, size=min(them, len(chua)), replace=False)] = True
    ct2 = ct.loc[co_tt].reset_index(drop=True)
    return ct2, tt2


# ---------------------------------------------------------------- mục tiêu / Ground Truth
def _khoa(u: np.ndarray, i: np.ndarray, n_i: int) -> np.ndarray:
    return u.astype("int64") * np.int64(n_i) + i.astype("int64")


def tao_muc_tieu(lich_su: pd.DataFrame, cua_so: pd.DataFrame, ngay_dang: np.ndarray,
                 moc: pd.Timestamp, n_cong_thuc: int) -> dict:
    """Tạo Ground Truth cho một mốc dự đoán.

    - ``lich_su``: tương tác *trước* mốc (dùng để xác định lịch sử và loại công thức đã tương tác).
    - ``cua_so``: tương tác trong cửa sổ mục tiêu [moc, moc + W).
    - Ground Truth = tương tác tích cực (thich == 1) của người dùng có lịch sử tích cực,
      công thức chưa từng tương tác và đã được đăng tại ``moc``.
    - ``quan_sat_khac``: tương tác đã quan sát nhưng không tích cực (3 sao trở xuống) trong cửa sổ,
      dùng cho Observed Negative Sampling; chúng thỏa cùng các điều kiện lọc như Ground Truth.
    """
    tk = {}
    nguoi_co_lich_su = np.unique(lich_su.loc[lich_su["thich"] == 1, "u"].to_numpy())
    tk["nguoi_dung_co_lich_su_tich_cuc"] = len(nguoi_co_lich_su)
    tk["tuong_tac_trong_cua_so"] = len(cua_so)
    nguoi_tich_cuc_cs = np.unique(cua_so.loc[cua_so["thich"] == 1, "u"].to_numpy())
    tk["nguoi_dung_du_dieu_kien_so_bo"] = int(np.isin(nguoi_tich_cuc_cs, nguoi_co_lich_su).sum())

    cs = cua_so.loc[np.isin(cua_so["u"].to_numpy(), nguoi_co_lich_su) &
                    cua_so["thich"].isin([0.0, 1.0])].copy()
    tk["muc_tieu_truoc_loc"] = int((cs["thich"] == 1).sum())
    khoa_ls = np.unique(_khoa(lich_su["u"].to_numpy(), lich_su["i"].to_numpy(), n_cong_thuc))
    da_tt = np.isin(_khoa(cs["u"].to_numpy(), cs["i"].to_numpy(), n_cong_thuc), khoa_ls)
    tk["muc_tieu_da_tuong_tac_bi_loai"] = int(((cs["thich"] == 1) & da_tt).sum())
    cs = cs.loc[~da_tt]
    chua_dang = ~(ngay_dang[cs["i"].to_numpy()] <= np.datetime64(moc.tz_convert("UTC").tz_localize(None)))
    tk["muc_tieu_chua_dang_bi_loai"] = int(((cs["thich"] == 1).to_numpy() & chua_dang).sum())
    cs = cs.loc[~chua_dang].drop_duplicates(["u", "i"])
    gt = cs.loc[cs["thich"] == 1, ["u", "i", "nhan_lien_quan"]].reset_index(drop=True)
    qs = cs.loc[cs["thich"] == 0, ["u", "i", "nhan_lien_quan", "loai_phan_hoi"]].reset_index(drop=True)
    # người dùng phải còn ít nhất một Ground Truth sau khi lọc
    nguoi_gt = np.unique(gt["u"].to_numpy())
    qs = qs.loc[np.isin(qs["u"].to_numpy(), nguoi_gt)].reset_index(drop=True)
    tk["nguoi_dung_co_ground_truth"] = len(nguoi_gt)
    tk["nguoi_dung_mat_het_gt"] = tk["nguoi_dung_du_dieu_kien_so_bo"] - len(nguoi_gt)
    tk["so_ground_truth"] = len(gt)
    tk["so_quan_sat_khac"] = len(qs)
    gt_moi_nguoi = gt.groupby("u").size()
    tk["gt_moi_nguoi_trung_vi"] = float(gt_moi_nguoi.median()) if len(gt_moi_nguoi) else 0.0
    tk["gt_moi_nguoi_trung_binh"] = float(gt_moi_nguoi.mean()) if len(gt_moi_nguoi) else 0.0
    tk["gt_moi_nguoi_toi_da"] = int(gt_moi_nguoi.max()) if len(gt_moi_nguoi) else 0
    return {"gt": gt, "quan_sat_khac": qs, "thong_ke": tk, "moc": moc}


def ngay_dang_np(ct: pd.DataFrame) -> np.ndarray:
    """Ngày đăng dạng datetime64[ns] không múi giờ (UTC) để so sánh nhanh."""
    return ct["ngay_dang"].dt.tz_convert("UTC").dt.tz_localize(None).to_numpy().astype("datetime64[ns]")


def tao_giai_doan_danh_gia(cs: ChiaThoiGian, ct: pd.DataFrame, tap: str, so_ngay: int) -> dict:
    """Mốc, lịch sử và Ground Truth cho Validation hoặc Test với cửa sổ ``so_ngay`` ngày."""
    if tap == "validation":
        moc, lich_su, nguon = cs.moc_validation, cs.train, cs.validation
    elif tap == "test":
        moc, lich_su, nguon = cs.moc_test, pd.concat([cs.train, cs.validation], ignore_index=True), cs.test
    else:
        raise ValueError(tap)
    ket_thuc = moc + pd.Timedelta(days=so_ngay)
    cua_so = nguon.loc[(nguon["ngay_danh_gia"] >= moc) & (nguon["ngay_danh_gia"] < ket_thuc)]
    kq = tao_muc_tieu(lich_su, cua_so, ngay_dang_np(ct), moc, len(ct))
    kq.update({"tap": tap, "so_ngay": so_ngay, "ket_thuc": ket_thuc,
               "cua_so_day_du": bool(ket_thuc <= nguon["ngay_danh_gia"].max() + pd.Timedelta(seconds=1)),
               "lich_su": lich_su})
    assert cua_so["ngay_danh_gia"].max() < ket_thuc
    kq["thong_ke"].update({"tap": tap, "so_ngay": so_ngay, "moc": str(moc), "ket_thuc": str(ket_thuc)})
    return kq


def tao_moc_huan_luyen(train: pd.DataFrame, ch: CauHinh) -> List[pd.Timestamp]:
    """Các mốc dự đoán trong Train: bắt đầu sau ``moc_dau_sau_ngay`` ngày, cách nhau
    ``buoc_moc_ngay`` ngày, mỗi cửa sổ ``cua_so_chinh`` ngày kết thúc trong Train."""
    bd, kt = train["ngay_danh_gia"].min(), train["ngay_danh_gia"].max()
    moc = bd + pd.Timedelta(days=ch.moc_dau_sau_ngay)
    ds = []
    while moc + pd.Timedelta(days=ch.cua_so_chinh) <= kt:
        ds.append(moc)
        moc = moc + pd.Timedelta(days=ch.buoc_moc_ngay)
    return ds


def tao_muc_tieu_huan_luyen(train: pd.DataFrame, ct: pd.DataFrame, ch: CauHinh) -> Tuple[List[dict], pd.DataFrame]:
    """Ground Truth và quan sát khác tại từng mốc huấn luyện (chỉ dùng dữ liệu Train)."""
    ds_moc = tao_moc_huan_luyen(train, ch)
    nd = ngay_dang_np(ct)
    out, tk = [], []
    ts = train["ngay_danh_gia"]
    for k, moc in enumerate(ds_moc):
        ket_thuc = moc + pd.Timedelta(days=ch.cua_so_chinh)
        assert ket_thuc <= train["ngay_danh_gia"].max(), "Cửa sổ huấn luyện vượt ranh giới Train"
        ls = train.loc[ts < moc]
        cs = train.loc[(ts >= moc) & (ts < ket_thuc)]
        m = tao_muc_tieu(ls, cs, nd, moc, len(ct))
        m["ma_moc"] = k
        m["thong_ke"].update({"ma_moc": k, "moc": str(moc)})
        out.append(m)
        tk.append(m["thong_ke"])
    return out, pd.DataFrame(tk)
