"""10 biểu đồ từ kết quả thật. Màu theo thứ tự cố định (palette đã kiểm tra CVD); luôn có chú giải
và nhãn giá trị trực tiếp (không chỉ dựa vào màu). Mỗi hình có tiêu đề, đơn vị, chú thích cấu hình."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

MAU = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
MUC = "#0b0b0b"; MUC_PHU = "#52514e"; LUOI = "#d9d8d3"; NEN = "#fcfcfb"
THU_TU_MO_HINH = ["Random", "Most Popular", "Content-Based TF-IDF", "BPR-MF", "ALS (implicit)", "LightGBM LambdaRank"]


def _dinh_dang(ax, tieu_de, xl=None, yl=None):
    ax.set_facecolor(NEN); ax.set_title(tieu_de, fontsize=11, color=MUC, loc="left", fontweight="bold")
    if xl: ax.set_xlabel(xl, fontsize=9, color=MUC_PHU)
    if yl: ax.set_ylabel(yl, fontsize=9, color=MUC_PHU)
    ax.grid(axis="y", color=LUOI, linewidth=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(LUOI)
    ax.tick_params(colors=MUC_PHU, labelsize=8)


def _luu(fig, duong_dan: Path, ghi_chu: str) -> Path:
    fig.text(0.01, 0.005, ghi_chu, fontsize=7, color=MUC_PHU, ha="left", va="bottom")
    fig.patch.set_facecolor(NEN)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    duong_dan = Path(duong_dan); duong_dan.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(duong_dan, dpi=200); plt.close(fig)
    return duong_dan


def _sap(ds, ten_cot="mo_hinh"):
    return [m for m in THU_TU_MO_HINH if m in set(ds[ten_cot])] + [m for m in dict.fromkeys(ds[ten_cot]) if m not in THU_TU_MO_HINH]


def _nhan_cot(ax, thanh, dp=3, ngang=False):
    for b in thanh:
        v = b.get_width() if ngang else b.get_height()
        if np.isnan(v):
            continue
        if ngang:
            ax.text(v, b.get_y() + b.get_height() / 2, f" {v:.{dp}f}", va="center", fontsize=7, color=MUC)
        else:
            ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.{dp}f}", ha="center", va="bottom", fontsize=6.5, color=MUC)


def hinh_so_sanh_mo_hinh(bang: pd.DataFrame, p: Path, ghi_chu: str, tap="test"):
    d = bang[bang["tap"] == tap]; ds = _sap(d)
    fig, axs = plt.subplots(1, 3, figsize=(12, 4))
    for ax, c in zip(axs, ["NDCG@10", "R@10", "HR@10"]):
        v = [float(d.loc[d["mo_hinh"] == m, c].iloc[0]) for m in ds]
        yerr = None
        if c == "NDCG@10" and "NDCG@10_ci95_thap" in d:
            lo = [float(d.loc[d["mo_hinh"] == m, "NDCG@10_ci95_thap"].iloc[0]) for m in ds]
            hi = [float(d.loc[d["mo_hinh"] == m, "NDCG@10_ci95_cao"].iloc[0]) for m in ds]
            yerr = [np.array(v) - lo, np.array(hi) - v]
        th = ax.bar(range(len(ds)), v, color=MAU[:len(ds)], width=0.78, yerr=yerr, ecolor=MUC_PHU, capsize=2,
                    linewidth=0, error_kw=dict(lw=0.8))
        _nhan_cot(ax, th); ax.set_xticks(range(len(ds))); ax.set_xticklabels([m.replace(" ", "\n", 1) for m in ds], fontsize=6.5)
        _dinh_dang(ax, c + (" (+ CI 95%)" if yerr else ""), None, "điểm trung bình trên người dùng (0–1)")
    fig.suptitle(f"So sánh hiệu suất các mô hình — tập {tap.capitalize()}", x=0.01, ha="left", fontsize=12, fontweight="bold")
    return _luu(fig, p, ghi_chu)


def hinh_kich_thuoc_ung_vien(bang: pd.DataFrame, p: Path, ghi_chu: str, chi_so="NDCG@10"):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for k, m in enumerate(_sap(bang)):
        d = bang[bang["mo_hinh"] == m].sort_values("so_mau_am")
        ax.plot(d["so_mau_am"] + 1, d[chi_so], marker="o", ms=4.5, lw=2, color=MAU[k], label=m)
    ax.set_xscale("log"); ax.legend(fontsize=7, frameon=False)
    _dinh_dang(ax, f"{chi_so} theo kích thước tập ứng viên (Ground Truth + n mẫu chưa quan sát)", "số mẫu chưa quan sát n (thang log)", chi_so)
    return _luu(fig, p, ghi_chu)


def hinh_sampled_vs_full(bang: pd.DataFrame, p: Path, ghi_chu: str, chi_so="NDCG@10"):
    ds = _sap(bang); gt = list(dict.fromkeys(bang["giao_thuc"]))
    fig, ax = plt.subplots(figsize=(8.5, 4.5)); w = 0.38
    for k, g in enumerate(gt):
        v = [float(bang[(bang["mo_hinh"] == m) & (bang["giao_thuc"] == g)][chi_so].iloc[0]) for m in ds]
        th = ax.bar(np.arange(len(ds)) + (k - 0.5) * w, v, w - 0.03, color=MAU[k * 2], label=g); _nhan_cot(ax, th)
    ax.set_xticks(range(len(ds))); ax.set_xticklabels([m.replace(" ", "\n", 1) for m in ds], fontsize=7); ax.legend(fontsize=8, frameon=False)
    _dinh_dang(ax, f"Sampled Ranking so với Full Ranking ({chi_so}, cùng nhóm người dùng)", None, chi_so)
    return _luu(fig, p, ghi_chu)


def hinh_negative_sampling(bang: pd.DataFrame, p: Path, ghi_chu: str, cot="NDCG@10_validation"):
    cl = list(dict.fromkeys(bang["chien_luoc"])); tl = list(dict.fromkeys(bang["ty_le_am"]))
    fig, ax = plt.subplots(figsize=(9, 4.5)); w = 0.8 / len(tl)
    for k, t in enumerate(tl):
        v = [float(bang[(bang["chien_luoc"] == c) & (bang["ty_le_am"] == t)][cot].iloc[0]) if ((bang["chien_luoc"] == c) & (bang["ty_le_am"] == t)).any() else np.nan for c in cl]
        th = ax.bar(np.arange(len(cl)) + (k - (len(tl) - 1) / 2) * w, v, w - 0.02, color=MAU[k], label=t); _nhan_cot(ax, th, 3)
    ax.set_xticks(range(len(cl))); ax.set_xticklabels(cl, fontsize=8); ax.legend(title="tỷ lệ âm : dương", fontsize=7, title_fontsize=7, frameon=False)
    _dinh_dang(ax, f"Ảnh hưởng của chiến lược và tỷ lệ negative sampling ({cot})", "chiến lược lấy mẫu âm", cot.split("_")[0])
    return _luu(fig, p, ghi_chu)


def hinh_ablation(bang: pd.DataFrame, p: Path, ghi_chu: str, tap="test"):
    d = bang[(bang["tap"] == tap) & (bang["ma"] != "A0")].copy()
    fig, ax = plt.subplots(figsize=(8.5, 4.5)); y = np.arange(len(d))
    dl = d["delta_NDCG@10_so_voi_A0"].to_numpy()
    xerr = [dl - d["ci95_thap"].to_numpy(), d["ci95_cao"].to_numpy() - dl]
    th = ax.barh(y, dl, color=[MAU[7] if v < 0 else MAU[2] for v in dl], height=0.6, xerr=xerr, ecolor=MUC_PHU, capsize=2)
    ax.axvline(0, color=MUC, lw=0.8); ax.set_yticks(y); ax.set_yticklabels([f"{m} {t}" for m, t in zip(d["ma"], d["mo_ta"])], fontsize=7.5)
    ax.invert_yaxis(); ax.grid(axis="x", color=LUOI, linewidth=0.6); ax.grid(axis="y", visible=False)
    for yy, v in zip(y, dl):
        ax.text(v, yy - 0.38, f"{v:+.3f}", fontsize=7, color=MUC, ha="center")
    _dinh_dang(ax, "Ablation: thay đổi NDCG@10 so với Full Model (A0), CI 95% bootstrap ghép cặp", "Δ NDCG@10 (âm = giảm khi bỏ nhóm đặc trưng)")
    ax.grid(axis="y", visible=False)
    return _luu(fig, p, ghi_chu)


def hinh_khoang_tin_cay(bang_kd: pd.DataFrame, p: Path, ghi_chu: str, chi_so="NDCG@10"):
    d = bang_kd[bang_kd["chi_so"] == chi_so].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 4)); y = np.arange(len(d))
    ax.errorbar(d["chenh_lech"], y, xerr=[d["chenh_lech"] - d["ci95_thap"], d["ci95_cao"] - d["chenh_lech"]], fmt="o",
                color=MAU[0], ecolor=MAU[0], capsize=3, ms=5)
    ax.axvline(0, color=MUC, lw=0.8); ax.set_yticks(y); ax.set_yticklabels([f"{a} − {b}" for a, b in zip(d["mo_hinh_A"], d["mo_hinh_B"])], fontsize=7.5)
    for yy, v, ph in zip(y, d["chenh_lech"], d["p_hoan_vi_holm"]):
        ax.text(v, yy - 0.25, f"{v:+.3f} (p_Holm={ph:.3g})", fontsize=6.5, ha="center", color=MUC)
    ax.invert_yaxis(); ax.grid(axis="x", color=LUOI, linewidth=0.6)
    _dinh_dang(ax, f"Chênh lệch {chi_so} giữa các mô hình (trung bình ghép cặp, CI 95%)", f"Δ {chi_so}")
    ax.grid(axis="y", visible=False)
    return _luu(fig, p, ghi_chu)


def hinh_nhom_nguoi_dung(bang: pd.DataFrame, p: Path, ghi_chu: str, chi_so="NDCG@10"):
    d = bang[bang["loai_nhom"] == "nguoi_dung"]; ds = _sap(d); nhom = list(dict.fromkeys(d["nhom"]))
    fig, ax = plt.subplots(figsize=(9, 4.5)); w = 0.8 / len(ds)
    for k, m in enumerate(ds):
        v = [float(d[(d["mo_hinh"] == m) & (d["nhom"] == g)][chi_so].iloc[0]) if ((d["mo_hinh"] == m) & (d["nhom"] == g)).any() else np.nan for g in nhom]
        ax.bar(np.arange(len(nhom)) + (k - (len(ds) - 1) / 2) * w, v, w - 0.02, color=MAU[k], label=m)
    ax.set_xticks(range(len(nhom))); ax.set_xticklabels(nhom); ax.legend(fontsize=7, frameon=False, ncol=2)
    _dinh_dang(ax, f"{chi_so} theo nhóm người dùng (số tương tác tích cực trước mốc)", "số công thức đã thích trước mốc dự đoán", chi_so)
    return _luu(fig, p, ghi_chu)


def hinh_pho_bien(bang: pd.DataFrame, p: Path, ghi_chu: str):
    ds = _sap(bang); nhom = list(dict.fromkeys(bang["nhom_pho_bien"]))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.5)); w = 0.8 / len(ds)
    for ax, c, yl in zip(axs, ["Recall@10_nhom", "ty_le_cho_top10_pct"], ["Recall@10 của Ground Truth trong nhóm", "% chỗ trong top-10 thuộc nhóm"]):
        for k, m in enumerate(ds):
            v = [float(bang[(bang["mo_hinh"] == m) & (bang["nhom_pho_bien"] == g)][c].iloc[0]) for g in nhom]
            ax.bar(np.arange(len(nhom)) + (k - (len(ds) - 1) / 2) * w, v, w - 0.02, color=MAU[k], label=m)
        ax.set_xticks(range(len(nhom))); ax.set_xticklabels([g.split(" (")[0] for g in nhom])
        _dinh_dang(ax, yl, "mức độ phổ biến của công thức (head/mid/tail)", yl)
    axs[0].legend(fontsize=6.5, frameon=False)
    fig.suptitle("Thiên lệch độ phổ biến", x=0.01, ha="left", fontsize=12, fontweight="bold")
    return _luu(fig, p, ghi_chu)


def hinh_do_bao_phu(bang: pd.DataFrame, p: Path, ghi_chu: str, tap="test"):
    d = bang[bang["tap"] == tap]; ds = _sap(d)
    fig, axs = plt.subplots(1, 3, figsize=(12, 4))
    for ax, c, dv in zip(axs, ["Coverage@10", "Novelty@10", "Diversity@10"], ["tỷ lệ danh mục (0–1)", "bit (−log2 p)", "1 − cosine TF-IDF"]):
        v = [float(d.loc[d["mo_hinh"] == m, c].iloc[0]) for m in ds]
        th = ax.bar(range(len(ds)), v, color=MAU[:len(ds)], width=0.78); _nhan_cot(ax, th, 3)
        ax.set_xticks(range(len(ds))); ax.set_xticklabels([m.replace(" ", "\n", 1) for m in ds], fontsize=6.5)
        _dinh_dang(ax, c, None, dv)
    fig.suptitle(f"Độ bao phủ danh mục, độ mới lạ và độ đa dạng (top-10) — {tap.capitalize()}", x=0.01, ha="left", fontsize=12, fontweight="bold")
    return _luu(fig, p, ghi_chu)


def hinh_thoi_gian(bang: pd.DataFrame, p: Path, ghi_chu: str):
    ds = bang["mo_hinh"].tolist(); fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for ax, c, dv in zip(axs, ["thoi_gian_huan_luyen_giay", "cham_diem_sampled_ms_moi_nguoi"],
                         ["giây (huấn luyện)", "mili-giây / người dùng (chấm điểm 1 000 ứng viên)"]):
        v = bang[c].to_numpy(dtype=float); th = ax.barh(range(len(ds)), np.maximum(v, 1e-3), color=MAU[:len(ds)], height=0.65)
        ax.set_yticks(range(len(ds))); ax.set_yticklabels(ds, fontsize=7.5); ax.invert_yaxis(); ax.set_xscale("log")
        for yy, x in zip(range(len(ds)), v):
            ax.text(max(x, 1e-3), yy, f" {x:.3g}", va="center", fontsize=7)
        ax.grid(axis="x", color=LUOI, linewidth=0.6); _dinh_dang(ax, dv, "thang log"); ax.grid(axis="y", visible=False)
    fig.suptitle("Thời gian xử lý", x=0.01, ha="left", fontsize=12, fontweight="bold")
    return _luu(fig, p, ghi_chu)
