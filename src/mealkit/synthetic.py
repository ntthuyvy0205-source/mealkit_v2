"""Sinh dữ liệu GIẢ có cùng lược đồ Food.com để kiểm thử mã (smoke test).

CẢNH BÁO: dữ liệu này chỉ để kiểm tra mã chạy đúng. Mọi con số sinh ra từ dữ liệu giả
KHÔNG được đưa vào bài báo.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd


def sinh_foodcom_gia(thu_muc: Path, so_cong_thuc=3000, so_nguoi=1500, so_danh_gia=40000, seed=7) -> None:
    rng = np.random.default_rng(seed)
    thu_muc = Path(thu_muc); thu_muc.mkdir(parents=True, exist_ok=True)
    tu_vung = [f"nl{j}" for j in range(240)]
    nhom = rng.integers(0, 8, size=so_cong_thuc)
    ma_ct = np.arange(1000, 1000 + so_cong_thuc) * 3 + 7
    ngay0 = pd.Timestamp("2002-01-01", tz="UTC")
    ngay_dang = ngay0 + pd.to_timedelta(rng.integers(0, 365 * 15, size=so_cong_thuc), unit="D")
    rows = []
    for k in range(so_cong_thuc):
        n_nl = int(rng.integers(3, 15))
        base = nhom[k] * 30
        nl = list(rng.choice(np.arange(base, base + 40) % 240, size=n_nl, replace=False))
        s = ", ".join(f'"{tu_vung[j]}"' for j in nl)
        phut = int(rng.integers(5, 150))
        h, m = divmod(phut, 60)
        iso = "PT" + (f"{h}H" if h else "") + (f"{m}M" if m or not h else "")
        calo = float(rng.gamma(4, 80))
        rows.append({"RecipeId": ma_ct[k], "Name": f"mon {k}", "AuthorId": 1, "AuthorName": "a",
                     "CookTime": iso, "PrepTime": "PT5M", "TotalTime": iso,
                     "DatePublished": ngay_dang[k].strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "Description": "x", "Images": "x", "RecipeCategory": "c", "Keywords": "k",
                     "RecipeIngredientQuantities": "c(\"1\")", "RecipeIngredientParts": f"c({s})",
                     "AggregatedRating": 4.0, "ReviewCount": 3, "Calories": calo,
                     "FatContent": calo / 20, "SaturatedFatContent": calo / 60,
                     "CholesterolContent": float(rng.gamma(2, 30)), "SodiumContent": float(rng.gamma(3, 150)),
                     "CarbohydrateContent": calo / 8, "FiberContent": float(rng.gamma(2, 2)),
                     "SugarContent": float(rng.gamma(2, 5)), "ProteinContent": calo / 25,
                     "RecipeServings": 4, "RecipeYield": "", "RecipeInstructions": "x"})
    ct = pd.DataFrame(rows)
    # thêm vài dòng bẩn để kiểm tra bộ lọc
    ban = ct.iloc[:5].copy()
    ban.loc[ban.index[0], "TotalTime"] = "PT0S"
    ban.loc[ban.index[1], "Calories"] = 0
    ban.loc[ban.index[2], "RecipeIngredientParts"] = "c(\"a\")"
    ban.loc[ban.index[3], "TotalTime"] = None
    ct = pd.concat([ct.iloc[5:], ban], ignore_index=True)
    ct.to_csv(thu_muc / "recipes.csv", index=False)

    # người dùng: sở thích theo nhóm + độ phổ biến công thức lệch đuôi dài
    so_thich = rng.dirichlet(np.ones(8) * 0.4, size=so_nguoi)
    do_pho_bien = rng.pareto(1.3, size=so_cong_thuc) + 1
    bat_dau_nd = ngay0 + pd.to_timedelta(rng.integers(365, 365 * 14, size=so_nguoi), unit="D")
    ma_nd = rng.integers(10_000, 10_000_000, size=so_nguoi)
    ma_nd = np.unique(ma_nd)[:so_nguoi]
    so_nguoi = len(ma_nd)
    hoat_dong = rng.pareto(1.1, size=so_nguoi) + 1
    xs_nd = hoat_dong / hoat_dong.sum()
    u = rng.choice(so_nguoi, size=so_danh_gia, p=xs_nd)
    dg_rows = []
    for e in range(so_danh_gia):
        uu = u[e]
        w = so_thich[uu][nhom] * do_pho_bien
        w = w / w.sum()
        i = rng.choice(so_cong_thuc, p=w)
        ngay = max(bat_dau_nd[uu], ngay_dang[i]) + pd.to_timedelta(int(rng.integers(0, 600)), unit="D")
        ngay = min(ngay, pd.Timestamp("2018-12-31", tz="UTC"))
        # điểm: phụ thuộc mức khớp nhóm
        khop = so_thich[uu][nhom[i]]
        p5 = 0.45 + 0.4 * khop
        r = rng.choice([0, 1, 2, 3, 4, 5], p=_chuan([0.03, 0.02, 0.02, 0.05, 0.25, p5]))
        dg_rows.append((e + 1, ma_ct[i], ma_nd[uu], r, ngay))
    dg = pd.DataFrame(dg_rows, columns=["ReviewId", "RecipeId", "AuthorId", "Rating", "DateSubmitted"])
    dg["AuthorName"] = "u"; dg["Review"] = "ok"
    dg["DateModified"] = dg["DateSubmitted"] + pd.to_timedelta(rng.integers(0, 2, size=len(dg)), unit="h")
    for c in ("DateSubmitted", "DateModified"):
        dg[c] = dg[c].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    # dòng bẩn: trùng ReviewId, mã công thức lạ, điểm lạ
    dg.loc[dg.index[:3], "RecipeId"] = -999
    dg.loc[dg.index[3], "Rating"] = 9
    dg.to_csv(thu_muc / "reviews.csv", index=False)


def _chuan(p):
    p = np.asarray(p, dtype=float)
    return p / p.sum()
