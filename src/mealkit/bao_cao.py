"""Sinh EXPERIMENT_REPORT.md từ các file kết quả THẬT đã lưu. Mọi câu kết luận được tạo bằng quy tắc từ số liệu;
nếu một file kết quả chưa có thì mục tương ứng ghi rõ 'chưa chạy' thay vì điền số."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from .config import CauHinh


def _doc(ch: CauHinh, ten: str) -> Optional[pd.DataFrame]:
    p = ch.thu_muc_bao_cao / ten
    return pd.read_csv(p) if p.exists() else None


def _md(df: pd.DataFrame, cot=None, dp=4, toi_da=40) -> str:
    d = df[cot] if cot else df
    d = d.head(toi_da).copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda x: "" if pd.isna(x) else f"{x:.{dp}f}")
    try:
        return d.to_markdown(index=False)
    except ImportError:                               # chưa cài tabulate
        return "```\n" + d.to_string(index=False) + "\n```"


def viet_experiment_report(ch: CauHinh, ten_tep: str = "EXPERIMENT_REPORT.md") -> Path:
    L = [f"# EXPERIMENT_REPORT — chế độ {ch.che_do}", "",
         "> Báo cáo này được sinh tự động từ các file CSV kết quả thật trong `bao_cao/`. "
         "Không có số liệu nào được nhập tay. Dữ liệu là Food.com (đánh giá công thức), **không phải** dữ liệu giao dịch Meal-kit thật.", "",
         "## 1. Cấu hình", "```", *[f"{k} = {v}" for k, v in ch.dict_tham_so().items() if k in (
             "che_do", "cua_so_chinh", "cac_cua_so", "so_ung_vien_chinh", "cac_kich_thuoc_ung_vien", "cac_ty_le_am", "ty_le_am_chinh",
             "cac_k", "seed_chinh", "cac_seed", "so_lan_bootstrap", "so_lan_hoan_vi", "che_do_dac_trung", "so_nguoi_full_ranking")], "```", ""]
    chia = _doc(ch, "thong_ke_chia_du_lieu.csv")
    L += ["## 2. Chia dữ liệu theo thời gian", _md(chia) if chia is not None else "_Chưa chạy notebook 01._", ""]
    gt = _doc(ch, "thong_ke_ground_truth.csv")
    if gt is not None:
        L += ["## 3. Ground Truth (Validation/Test, các cửa sổ)", _md(gt, ["tap", "so_ngay", "cua_so_day_du", "nguoi_dung_co_ground_truth",
                                                                          "so_ground_truth", "gt_moi_nguoi_trung_binh", "gt_moi_nguoi_trung_vi"]), ""]
    so = _doc(ch, "ket_qua_so_sanh_mo_hinh.csv")
    L.append("## 4. So sánh mô hình (ứng viên = Ground Truth + 999 mẫu chưa quan sát)")
    if so is not None:
        t = so[so["tap"] == "test"].sort_values("NDCG@10", ascending=False)
        L += [_md(t, ["mo_hinh", "NDCG@10", "NDCG@10_ci95_thap", "NDCG@10_ci95_cao", "R@10", "HR@10", "MAP", "MRR", "Coverage@10", "Novelty@10", "Diversity@10", "so_nguoi"]), ""]
        top = t.iloc[0]["mo_hinh"]
        L.append(f"**Mô hình có NDCG@10 cao nhất trên Test: {top}.** (Kết luận về ý nghĩa thống kê xem mục 5.)")
        L.append("")
    else:
        L += ["_Chưa chạy._", ""]
    kd = _doc(ch, "ket_qua_statistical_test.csv")
    L.append("## 5. Kiểm định thống kê (ghép cặp theo người dùng, hiệu chỉnh Holm)")
    if kd is not None:
        n = kd[kd["chi_so"] == "NDCG@10"]
        L += [_md(n, ["mo_hinh_A", "mo_hinh_B", "chenh_lech", "ci95_thap", "ci95_cao", "p_hoan_vi_holm", "p_wilcoxon_holm", "cohen_dz", "ket_luan"]), ""]
        kem = n[n["chenh_lech"] < 0]
        if len(kem):
            L.append("**Lưu ý trung thực:** có mô hình đạt NDCG@10 cao hơn mô hình chính: " + ", ".join(kem["mo_hinh_B"]) + ".")
        khong = n[n["ket_luan"] == "không khác biệt có ý nghĩa"]
        if len(khong):
            L.append("**Không khác biệt có ý nghĩa (sau Holm):** " + ", ".join(khong["mo_hinh_B"]) + ".")
        L.append("")
    else:
        L += ["_Chưa chạy._", ""]
    for ten, tieu, cot in [
        ("ket_qua_candidate_size.csv", "6. Kích thước tập ứng viên", ["mo_hinh", "so_mau_am", "NDCG@10", "HR@10", "R@10"]),
        ("ket_qua_full_ranking.csv", "7. Sampled so với Full Ranking", ["mo_hinh", "giao_thuc", "NDCG@10", "HR@10", "R@10", "so_nguoi", "hang_NDCG@10_trong_giao_thuc"]),
        ("ket_qua_negative_sampling.csv", "8. Negative sampling", ["chien_luoc", "ty_le_am", "so_mau_am", "NDCG@10_validation", "NDCG@10_test", "duoc_chon_theo_validation"]),
        ("ket_qua_ablation.csv", "9. Ablation (Test)", ["ma", "mo_ta", "so_dac_trung", "NDCG@10", "delta_NDCG@10_so_voi_A0", "ci95_thap", "ci95_cao", "ket_luan"]),
        ("ket_qua_popularity_bias.csv", "10. Thiên lệch độ phổ biến", ["mo_hinh", "nhom_pho_bien", "Recall@10_nhom", "ty_le_cho_top10_pct"]),
        ("ket_qua_cold_start.csv", "11. Cold-start", ["mo_hinh", "loai_nhom", "nhom", "so_nguoi", "NDCG@10", "Recall@10_nhom"]),
        ("ket_qua_evaluation_window.csv", "12. Cửa sổ đánh giá", ["tap", "cua_so_ngay", "mo_hinh", "so_nguoi", "so_ground_truth", "cua_so_day_du", "NDCG@10"]),
        ("ket_qua_benchmark.csv", "13. Benchmark thời gian", None),
    ]:
        d = _doc(ch, ten)
        L.append(f"## {tieu}")
        if d is None:
            L += ["_Chưa chạy._", ""]; continue
        if ten == "ket_qua_ablation.csv":
            d = d[d["tap"] == "test"]
        if ten == "ket_qua_candidate_size.csv":
            d = d[d["tap"] == "test"]
        if ten in ("ket_qua_popularity_bias.csv", "ket_qua_cold_start.csv"):
            d = d[d["tap"] == "test"]
        if ten == "ket_qua_evaluation_window.csv":
            d = d[d["mo_hinh"].isin(["LightGBM LambdaRank", "Most Popular"])]
        L += [_md(d, cot, toi_da=60), ""]
    ms = _doc(ch, "ket_qua_multiple_seeds.csv")
    L.append("## 14. Nhiều seed (trung bình ± độ lệch chuẩn của NDCG@10)")
    if ms is not None:
        g = ms.groupby(["nguon", "mo_hinh"])["NDCG@10"].agg(["mean", "std", "min", "max"]).reset_index()
        L += [_md(g, dp=4), ""]
    else:
        L += ["_Chưa chạy._", ""]
    L += ["## 15. Giới hạn và lưu ý",
          "- Food.com là dữ liệu đánh giá công thức, không phải giao dịch Meal-kit; kết quả không suy ra trực tiếp cho thị trường Meal-kit.",
          "- Chỉ số trên tập ứng viên lấy mẫu (sampled) có thiên lệch so với xếp hạng toàn danh mục; xem mục 6–7.",
          "- Công thức chưa quan sát được coi là 'giả định âm' khi huấn luyện, không phải phản hồi tiêu cực thật.",
          "- Người dùng được đưa vào đánh giá phải có lịch sử tích cực trước mốc, nên kết quả không áp dụng cho người dùng hoàn toàn mới.",
          "- Test chỉ dùng để kiểm chứng cấu hình đã chọn trên Validation.", ""]
    p = ch.thu_muc_bao_cao / ten_tep
    p.write_text("\n".join(L), encoding="utf-8")
    return p
