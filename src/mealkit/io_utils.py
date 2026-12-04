"""Lưu/đọc kết quả trung gian có kiểm soát phiên bản.

Nguyên tắc (yêu cầu mục 8):
- Mỗi kết quả trung gian gắn với *khóa* gồm: tham số, tệp đầu vào và mã nguồn
  của các module liên quan. Khóa đổi -> không dùng lại, tính lại.
- Trước khi ghi đè kết quả cũ, bản cũ được chuyển vào thư mục ``_sao_luu``.
"""
from __future__ import annotations

import hashlib
import json
import logging
import pickle
import shutil
import time
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

import numpy as np
import pandas as pd

LOG = logging.getLogger("mealkit")


def thiet_lap_logging(muc: int = logging.INFO) -> logging.Logger:
    if not LOG.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s",
                                         "%H:%M:%S"))
        LOG.addHandler(h)
    LOG.setLevel(muc)
    return LOG


def tien_do(iterable, **kw):
    """Thanh tiến trình (dùng tqdm nếu có, không thì trả nguyên iterable)."""
    try:
        from tqdm.auto import tqdm
        return tqdm(iterable, **kw)
    except Exception:  # pragma: no cover
        return iterable


_THU_MUC_GOI = Path(__file__).resolve().parent


def ma_nguon(cac_module: Sequence[str]) -> str:
    """Băm nội dung các file module (ví dụ ['data', 'features'])."""
    h = hashlib.sha1()
    for ten in sorted(cac_module):
        p = _THU_MUC_GOI / f"{ten}.py"
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def dau_tep(p: Path) -> str:
    p = Path(p)
    if not p.exists():
        return "khong_ton_tai"
    s = p.stat()
    return f"{s.st_size}-{int(s.st_mtime)}"


def _json_an_toan(o: Any):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, Path):
        return str(o)
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def tao_khoa(tham_so: dict, tep_vao: Iterable[Path] = (), module: Sequence[str] = ()) -> str:
    noi_dung = {
        "tham_so": tham_so,
        "tep_vao": [dau_tep(p) for p in tep_vao],
        "ma_nguon": ma_nguon(module) if module else "",
    }
    s = json.dumps(noi_dung, sort_keys=True, default=_json_an_toan)
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


class BoNho:
    """Kho kết quả trung gian có khóa."""

    def __init__(self, thu_muc: Path):
        self.thu_muc = Path(thu_muc)
        self.thu_muc.mkdir(parents=True, exist_ok=True)
        self.thu_muc_sao_luu = self.thu_muc / "_sao_luu"

    def _duong_dan(self, ten: str) -> Path:
        return self.thu_muc / f"{ten}.pkl"

    def _duong_dan_khoa(self, ten: str) -> Path:
        return self.thu_muc / f"{ten}.khoa.json"

    def co(self, ten: str, khoa: str) -> bool:
        pk = self._duong_dan_khoa(ten)
        if not (self._duong_dan(ten).exists() and pk.exists()):
            return False
        try:
            return json.loads(pk.read_text(encoding="utf-8")).get("khoa") == khoa
        except Exception:
            return False

    def sao_luu_neu_co(self, ten: str) -> None:
        for p in (self._duong_dan(ten), self._duong_dan_khoa(ten)):
            if p.exists():
                self.thu_muc_sao_luu.mkdir(exist_ok=True)
                dich = self.thu_muc_sao_luu / f"{p.stem}.{time.strftime('%Y%m%d-%H%M%S')}{p.suffix}"
                shutil.move(str(p), str(dich))
                LOG.info("Đã sao lưu bản cũ: %s", dich.name)

    def luu(self, ten: str, doi_tuong: Any, khoa: str) -> None:
        self.sao_luu_neu_co(ten)
        with open(self._duong_dan(ten), "wb") as f:
            pickle.dump(doi_tuong, f, protocol=pickle.HIGHEST_PROTOCOL)
        self._duong_dan_khoa(ten).write_text(
            json.dumps({"khoa": khoa, "thoi_diem": time.strftime("%Y-%m-%d %H:%M:%S")}),
            encoding="utf-8")

    def doc(self, ten: str) -> Any:
        with open(self._duong_dan(ten), "rb") as f:
            return pickle.load(f)

    def lay_hoac_tinh(self, ten: str, ham: Callable[[], Any], tham_so: dict,
                      tep_vao: Iterable[Path] = (), module: Sequence[str] = ()) -> Any:
        """Đọc kết quả đã lưu nếu khóa khớp; nếu không thì tính lại và lưu."""
        khoa = tao_khoa(tham_so, tep_vao, module)
        if self.co(ten, khoa):
            LOG.info("[cache] dùng lại '%s' (khóa %s)", ten, khoa)
            return self.doc(ten)
        LOG.info("[tính] '%s' (khóa %s)", ten, khoa)
        t0 = time.perf_counter()
        kq = ham()
        self.luu(ten, kq, khoa)
        LOG.info("[xong] '%s' trong %.1f giây", ten, time.perf_counter() - t0)
        return kq


def luu_csv_an_toan(df: pd.DataFrame, duong_dan: Path, ghi_de: bool = True) -> Path:
    """Lưu CSV; nếu file đã có thì sao lưu bản cũ trước khi ghi."""
    duong_dan = Path(duong_dan)
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    if duong_dan.exists():
        if not ghi_de:
            LOG.info("Giữ nguyên %s (đã tồn tại)", duong_dan.name)
            return duong_dan
        sl = duong_dan.parent / "_sao_luu"
        sl.mkdir(exist_ok=True)
        shutil.copy2(duong_dan, sl / f"{duong_dan.stem}.{time.strftime('%Y%m%d-%H%M%S')}{duong_dan.suffix}")
    df.to_csv(duong_dan, index=False, encoding="utf-8-sig")
    return duong_dan
