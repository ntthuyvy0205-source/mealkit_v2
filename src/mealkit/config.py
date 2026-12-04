"""Cấu hình tập trung cho toàn bộ project.

- Không hardcode đường dẫn tuyệt đối: thư mục gốc được suy ra từ vị trí
  project (thư mục chứa ``src/``) hoặc biến môi trường ``MEALKIT_ROOT``.
- Hai chế độ: ``QUICK`` (thử nhanh để bắt lỗi) và ``FULL`` (chạy đầy đủ).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Tuple, Dict


def tim_thu_muc_goc(bat_dau: Path | None = None) -> Path:
    """Tìm thư mục gốc project: ưu tiên biến môi trường MEALKIT_ROOT,
    sau đó đi ngược từ thư mục hiện tại đến nơi có ``src/mealkit``."""
    env = os.environ.get("MEALKIT_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    p = (bat_dau or Path.cwd()).resolve()
    for cha in [p, *p.parents]:
        if (cha / "src" / "mealkit").is_dir():
            return cha
    return p


@dataclass
class CauHinh:
    che_do: str = "FULL"                       # "QUICK" hoặc "FULL"
    thu_muc_goc: Path = field(default_factory=tim_thu_muc_goc)

    # ----- dữ liệu nguồn -----
    ten_thu_muc_nguon: str = "Foodcom"         # chứa recipes.csv, reviews.csv
    # ----- làm sạch / lọc Meal-kit -----
    thoi_gian_phut: Tuple[float, float] = (1, 120)
    so_nguyen_lieu: Tuple[int, int] = (2, 20)
    # ----- chia thời gian -----
    ty_le_train: float = 0.70
    ty_le_validation: float = 0.15
    # ----- cửa sổ đánh giá -----
    cua_so_chinh: int = 180
    cac_cua_so: Tuple[int, ...] = (30, 90, 180, 365)
    # ----- mốc huấn luyện -----
    moc_dau_sau_ngay: int = 365
    buoc_moc_ngay: int = 180
    # ----- lấy mẫu ứng viên đánh giá -----
    so_ung_vien_chinh: int = 999
    cac_kich_thuoc_ung_vien: Tuple[int, ...] = (49, 99, 499, 999, 4999)
    # ----- lấy mẫu âm khi huấn luyện -----
    so_am_toi_da_cu: int = 99                  # cấu hình đối chứng cũ
    cac_ty_le_am: Tuple[int, ...] = (1, 5, 10, 20)
    ty_le_am_chinh: int = 20
    kich_thuoc_ho_hard: int = 1000             # số ứng viên ngẫu nhiên để chọn hard negative
    # ----- nhãn -----
    trong_so_tin_cay: Dict[str, float] = field(default_factory=lambda: {
        "duong": 1.0, "trung_lap": 0.5, "am": 1.0, "chua_quan_sat": 0.2})
    # ----- chỉ số -----
    cac_k: Tuple[int, ...] = (5, 10, 20)
    k_chinh: int = 10
    # ----- seed -----
    seed_chinh: int = 42
    cac_seed: Tuple[int, ...] = (42, 123, 2024, 2025, 2026)
    # ----- kiểm định -----
    so_lan_bootstrap: int = 10_000
    so_lan_hoan_vi: int = 10_000
    # ----- mô hình -----
    so_lan_thu_tham_so: int = 20               # random search LightGBM
    so_vong_toi_da: int = 300
    # ----- full ranking -----
    so_nguoi_full_ranking: int | None = 1000   # số người dùng lấy mẫu cho Full Ranking của LightGBM; None = tất cả
    # ----- giá trị tham chiếu từ notebook CŨ (chỉ để đối chiếu, không phải kết quả mới) -----
    moc_validation_cu: str = "2010-06-25 05:57:57+00:00"
    moc_test_cu: str = "2013-02-14 19:11:31+00:00"
    so_moc_huan_luyen_cu: int = 19
    tong_muc_tieu_huan_luyen_truoc_loc_cu: int = 567863
    tong_muc_tieu_huan_luyen_sau_loc_cu: int = 481710
    # ----- huấn luyện LightGBM -----
    so_nguoi_huan_luyen_moi_moc: int | None = 8000   # số người dùng lấy mẫu mỗi mốc huấn luyện (None = tất cả)
    so_duong_toi_da_moi_nguoi: int = 10              # số mẫu dương tối đa mỗi (mốc, người dùng)
    so_am_co_dinh_cu: int = 99                       # cấu hình cũ: 99 mẫu âm cố định mỗi nhóm
    K_ung_vien_kho: int = 200                        # kích thước nhóm "hard negative"
    che_do_nhan: str = "nhi_phan"                    # "nhi_phan" | "phan_bac" (nhãn 2/3 cho 4/5 sao) | "tin_cay" (nhị phân + trọng số mẫu)
    trong_so_am_gia_dinh: float = 0.5                # trọng số mẫu âm GIẢ ĐỊNH khi che_do_nhan = "tin_cay" (âm thật = 1.0)
    # ----- đặc trưng -----
    tfidf_min_df: int = 5
    tfidf_max_dac_trung: int = 5000
    so_chieu_svd: int = 32
    ngay_pho_bien_gan: int = 90                # cửa sổ "phổ biến gần đây"
    che_do_dac_trung: str = "A"                # "A" = fit tại từng mốc; "B" = fit một lần tại mốc đầu; "cu" = fit toàn bộ (CHỈ để so sánh rò rỉ)
    so_phan_tu_moi_khoi: int = 12_000_000
    # ----- chế độ QUICK -----
    ty_le_nguoi_dung_quick: float = 0.10
    so_cong_thuc_toi_da_quick: int = 60_000

    def __post_init__(self):
        self.thu_muc_goc = Path(self.thu_muc_goc)
        self.che_do = self.che_do.upper()
        assert self.che_do in ("QUICK", "FULL"), "che_do phải là QUICK hoặc FULL"
        if self.che_do == "QUICK":
            self.so_lan_bootstrap = min(self.so_lan_bootstrap, 1000)
            self.so_lan_hoan_vi = min(self.so_lan_hoan_vi, 1000)
            self.so_lan_thu_tham_so = min(self.so_lan_thu_tham_so, 3)
            self.so_vong_toi_da = min(self.so_vong_toi_da, 100)
            self.cac_seed = self.cac_seed[:3]
            if self.so_nguoi_huan_luyen_moi_moc: self.so_nguoi_huan_luyen_moi_moc = min(self.so_nguoi_huan_luyen_moi_moc, 1500)
            self.cac_kich_thuoc_ung_vien = tuple(
                n for n in self.cac_kich_thuoc_ung_vien if n <= 999)
            self.cac_ty_le_am = tuple(n for n in self.cac_ty_le_am if n in (5, 20))
            self.so_nguoi_full_ranking = min(self.so_nguoi_full_ranking or 300, 300)

    # ----- đường dẫn (không hardcode ổ đĩa) -----
    @property
    def thu_muc_nguon(self) -> Path:
        return self.thu_muc_goc / self.ten_thu_muc_nguon

    @property
    def thu_muc_ra(self) -> Path:
        ten = "v2_quick" if self.che_do == "QUICK" else "v2"
        return self.thu_muc_goc / "data" / ten

    @property
    def thu_muc_bao_cao(self) -> Path:
        return self.thu_muc_ra / "bao_cao"

    @property
    def thu_muc_hinh(self) -> Path:
        return self.thu_muc_ra / "hinh"

    def tao_thu_muc(self) -> None:
        for p in (self.thu_muc_ra, self.thu_muc_bao_cao, self.thu_muc_hinh):
            p.mkdir(parents=True, exist_ok=True)

    def dict_tham_so(self) -> dict:
        d = asdict(self)
        d["thu_muc_goc"] = str(self.thu_muc_goc)
        return d

    def luu_json(self) -> Path:
        self.tao_thu_muc()
        p = self.thu_muc_ra / "cau_hinh_su_dung.json"
        p.write_text(json.dumps(self.dict_tham_so(), ensure_ascii=False, indent=2,
                                default=str), encoding="utf-8")
        return p


def tao_cau_hinh(che_do: str | None = None, **ghi_de) -> CauHinh:
    """Tạo cấu hình. Chế độ lấy theo thứ tự: tham số, biến MEALKIT_MODE, mặc định FULL.
    Có thể ghi đè bất kỳ trường nào bằng tham số từ khóa."""
    che_do = (che_do or os.environ.get("MEALKIT_MODE") or "FULL").upper()
    return CauHinh(che_do=che_do, **ghi_de)
