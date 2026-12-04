
#### CELL 1
# Bước 0 – Kiểm tra môi trường (chạy ô này đầu tiên)
# Windows Smart App Control chặn một số file DLL chưa ký số của scipy/scikit-learn/lightgbm bản mới
# (lỗi "DLL load failed ... An Application Control policy has blocked this file").
# Ô này cài các phiên bản đã kiểm tra chạy được; nếu có cài mới thì Restart Kernel một lần.
import sys, subprocess
from importlib.metadata import version, PackageNotFoundError

PINS = {"scipy": "1.16.3", "scikit-learn": "1.7.2", "lightgbm": "4.6.0"}

def _ver(pkg):
    try:
        return version(pkg)
    except PackageNotFoundError:
        return None

can_cai = [f"{p}=={v}" for p, v in PINS.items() if _ver(p) != v]
if can_cai:
    print("Cài lại:", ", ".join(can_cai))
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *can_cai])
    print("Đã cài xong. Hãy Restart Kernel rồi chạy lại từ đầu.")
else:
    import scipy.linalg, scipy.sparse
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize, StandardScaler
    import lightgbm
    print("Môi trường OK:", ", ".join(f"{p} {v}" for p, v in PINS.items()))

#### CELL 4
import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# BƯỚC 14.1 – ĐÁNH GIÁ TOP-10 TRÊN TEST
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

K = 10

# 1. Nạp Ground Truth Test
ground_truth = pd.read_csv(
    thu_muc / "ground_truth_test.csv",
    usecols=[
        "ma_nguoi_dung",
        "cong_thuc_ground_truth"
    ]
)

ground_truth["tap_ground_truth"] = (
    ground_truth["cong_thuc_ground_truth"]
    .apply(lambda x: set(json.loads(x)))
)

ground_truth = ground_truth.set_index(
    "ma_nguoi_dung"
)

assert len(ground_truth) == 3_138

# 2. Danh sách các phương pháp
cac_phuong_phap = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

ket_qua_tong_hop = []
ket_qua_tung_nguoi = []

# 3. Hàm tính NDCG@10
def tinh_ndcg10(danh_sach, ground_truth_user):
    do_phu_hop = np.array(
        [
            int(ma in ground_truth_user)
            for ma in danh_sach
        ],
        dtype=np.float64
    )

    he_so_giam = 1.0 / np.log2(
        np.arange(2, K + 2)
    )

    dcg = np.sum(
        do_phu_hop * he_so_giam
    )

    so_phu_hop_ly_tuong = min(
        len(ground_truth_user),
        K
    )

    idcg = np.sum(
        he_so_giam[:so_phu_hop_ly_tuong]
    )

    return dcg / idcg if idcg > 0 else 0.0

# 4. Đánh giá từng phương pháp
for ten_phuong_phap, ten_file in cac_phuong_phap.items():

    print(f"Đang đánh giá: {ten_phuong_phap}")

    top10 = pd.read_csv(
        thu_muc / ten_file,
        usecols=[
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "thu_hang"
        ]
    )

    top10.sort_values(
        ["ma_nguoi_dung", "thu_hang"],
        inplace=True
    )

    # Kiểm tra tính toàn vẹn
    assert len(top10) == 31_380

    assert (
        top10["ma_nguoi_dung"].nunique()
        == 3_138
    )

    assert not top10.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    assert (
        set(top10["ma_nguoi_dung"])
        == set(ground_truth.index)
    )

    assert (
        top10.groupby("ma_nguoi_dung")
        .size() == K
    ).all()

    precision_list = []
    recall_list = []
    ndcg_list = []

    # 5. Tính theo từng người dùng
    for ma_nguoi_dung, nhom in top10.groupby(
        "ma_nguoi_dung",
        sort=False
    ):

        danh_sach = (
            nhom["ma_cong_thuc"].tolist()
        )

        gt_user = ground_truth.at[
            ma_nguoi_dung,
            "tap_ground_truth"
        ]

        so_trung = len(
            set(danh_sach) & gt_user
        )

        precision = so_trung / K
        recall = so_trung / len(gt_user)

        ndcg = tinh_ndcg10(
            danh_sach,
            gt_user
        )

        precision_list.append(precision)
        recall_list.append(recall)
        ndcg_list.append(ndcg)

        ket_qua_tung_nguoi.append({
            "phuong_phap": ten_phuong_phap,
            "ma_nguoi_dung": ma_nguoi_dung,
            "precision10": precision,
            "recall10": recall,
            "ndcg10": ndcg
        })

    # 6. Trung bình trên toàn bộ người dùng
    ket_qua_tong_hop.append({
        "phuong_phap": ten_phuong_phap,
        "precision10": np.mean(precision_list),
        "recall10": np.mean(recall_list),
        "ndcg10": np.mean(ndcg_list),
        "so_nguoi_dung": len(precision_list)
    })

# 7. Tạo bảng tổng hợp
bang_ket_qua = pd.DataFrame(
    ket_qua_tong_hop
)

bang_tung_nguoi = pd.DataFrame(
    ket_qua_tung_nguoi
)

# 8. Lưu kết quả
bang_ket_qua.to_csv(
    thu_muc / "ket_qua_danh_gia_test.csv",
    index=False,
    encoding="utf-8-sig"
)

bang_tung_nguoi.to_csv(
    thu_muc / "ket_qua_danh_gia_tung_nguoi_test.csv",
    index=False,
    encoding="utf-8-sig"
)

# 9. In kết quả
print("\n===== SO SÁNH BA PHƯƠNG PHÁP =====")

print(
    bang_ket_qua.round(6).to_string(
        index=False
    )
)

print("\nKiểm tra: ĐẠT")
print("===== HOÀN THÀNH BƯỚC 14.1 =====")


#### CELL 5
# =====================================================
# KIỂM TOÁN BƯỚC 14.1
# PRECISION@10, RECALL@10, NDCG@10 TRÊN TEST
#
# 3 PHƯƠNG PHÁP - CÙNG 3.138 NGƯỜI DÙNG
# CHỈ ĐỌC - KHÔNG GHI ĐÈ FILE
# =====================================================

import json
import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

K = 10

CAC_PHUONG_PHAP = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

# 1. Đọc Ground Truth Test
gt = pd.read_csv(
    THU_MUC / "ground_truth_test.csv",
    usecols=[
        "ma_nguoi_dung",
        "cong_thuc_ground_truth",
        "so_cong_thuc_ground_truth"
    ]
)

assert len(gt) == 3138
assert gt["ma_nguoi_dung"].is_unique

gt_theo_nguoi = {}

for dong in gt.itertuples(index=False):

    u = int(dong.ma_nguoi_dung)

    ds = [
        int(ma)
        for ma in json.loads(
            dong.cong_thuc_ground_truth
        )
    ]

    assert len(ds) == int(
        dong.so_cong_thuc_ground_truth
    )

    assert len(ds) > 0
    assert len(ds) == len(set(ds))

    gt_theo_nguoi[u] = set(ds)

assert sum(
    len(ds)
    for ds in gt_theo_nguoi.values()
) == 14144

nguoi_dung = np.array(
    sorted(gt_theo_nguoi.keys()),
    dtype=np.int64
)

so_gt = np.array(
    [
        len(gt_theo_nguoi[int(u)])
        for u in nguoi_dung
    ],
    dtype=np.int64
)

# 2. Chuẩn bị hệ số NDCG@10
he_so_giam = (
    1.0 / np.log2(
        np.arange(2, K + 2)
    )
)

idcg_luy_ke = np.concatenate([
    [0.0],
    np.cumsum(he_so_giam)
])

idcg = idcg_luy_ke[
    np.minimum(so_gt, K)
]

assert (idcg > 0).all()

# 3. Tính lại chỉ số theo từng người dùng
ket_qua_tung_nguoi = []
ket_qua_tong_hop = []

for ten, ten_file in CAC_PHUONG_PHAP.items():

    top = pd.read_csv(
        THU_MUC / ten_file,
        usecols=[
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "thu_hang"
        ]
    )

    top = (
        top.sort_values(
            ["ma_nguoi_dung", "thu_hang"],
            kind="stable"
        )
        .reset_index(drop=True)
    )

    assert len(top) == 31380

    assert not top.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    assert not top.duplicated(
        ["ma_nguoi_dung", "thu_hang"]
    ).any()

    # Mỗi người dùng xuất hiện đúng 10 lần
    np.testing.assert_array_equal(
        top["ma_nguoi_dung"].to_numpy(
            dtype=np.int64
        ),
        np.repeat(nguoi_dung, K)
    )

    # Thứ hạng mỗi nhóm phải là 1,2,...,10
    np.testing.assert_array_equal(
        top["thu_hang"].to_numpy(
            dtype=np.int64
        ),
        np.tile(
            np.arange(1, K + 1),
            len(nguoi_dung)
        )
    )

    # 4. Tính nhãn phù hợp độc lập
    nhan = np.fromiter(
        (
            int(
                int(r) in gt_theo_nguoi[int(u)]
            )
            for u, r in zip(
                top["ma_nguoi_dung"],
                top["ma_cong_thuc"]
            )
        ),
        dtype=np.int8,
        count=len(top)
    ).reshape(-1, K)

    # 5. Tính Precision@10
    so_trung = nhan.sum(axis=1)

    precision = so_trung / K

    # 6. Tính Recall@10
    recall = so_trung / so_gt

    # 7. Tính NDCG@10
    dcg = nhan @ he_so_giam

    ndcg = dcg / idcg

    assert np.isfinite(precision).all()
    assert np.isfinite(recall).all()
    assert np.isfinite(ndcg).all()

    assert (
        (precision >= 0)
        & (precision <= 1)
    ).all()

    assert (
        (recall >= 0)
        & (recall <= 1)
    ).all()

    assert (
        (ndcg >= 0)
        & (ndcg <= 1 + 1e-12)
    ).all()

    # 8. Kết quả từng người dùng
    bang_nguoi = pd.DataFrame({
        "phuong_phap": ten,
        "ma_nguoi_dung": nguoi_dung,
        "precision10": precision,
        "recall10": recall,
        "ndcg10": ndcg
    })

    ket_qua_tung_nguoi.append(
        bang_nguoi
    )

    # 9. Macro-average trên 3.138 người dùng
    ket_qua_tong_hop.append({
        "phuong_phap": ten,
        "precision10": float(
            precision.mean()
        ),
        "recall10": float(
            recall.mean()
        ),
        "ndcg10": float(
            ndcg.mean()
        ),
        "so_nguoi_dung": len(nguoi_dung),
        "tong_luot_trung": int(
            so_trung.sum()
        )
    })

    print(
        f"Đã tính lại {ten}: "
        f"{int(so_trung.sum()):,} lượt trúng"
    )

# 10. Ghép kết quả tính lại
bang_nguoi_tinh_lai = pd.concat(
    ket_qua_tung_nguoi,
    ignore_index=True
)

bang_tong_tinh_lai = pd.DataFrame(
    ket_qua_tong_hop
)

assert len(bang_nguoi_tinh_lai) == 3138 * 3
assert len(bang_tong_tinh_lai) == 3

# 11. Đọc bảng từng người dùng đã lưu
bang_nguoi_luu = pd.read_csv(
    THU_MUC / "ket_qua_danh_gia_tung_nguoi_test.csv"
)

COT_KHOA = [
    "phuong_phap",
    "ma_nguoi_dung"
]

COT_CHI_SO = [
    "precision10",
    "recall10",
    "ndcg10"
]

assert len(bang_nguoi_luu) == 3138 * 3

assert not bang_nguoi_luu.duplicated(
    COT_KHOA
).any()

# 12. Đối chiếu từng người dùng
doi_chieu_nguoi = bang_nguoi_tinh_lai.merge(
    bang_nguoi_luu,
    on=COT_KHOA,
    how="outer",
    suffixes=("_tinh_lai", "_da_luu"),
    indicator=True,
    validate="one_to_one"
)

assert (
    doi_chieu_nguoi["_merge"] == "both"
).all()

sai_lech_max = {}

for chi_so in COT_CHI_SO:

    a = doi_chieu_nguoi[
        f"{chi_so}_tinh_lai"
    ].to_numpy(dtype=np.float64)

    b = doi_chieu_nguoi[
        f"{chi_so}_da_luu"
    ].to_numpy(dtype=np.float64)

    np.testing.assert_allclose(
        a, b,
        atol=1e-12,
        rtol=0
    )

    sai_lech_max[chi_so] = float(
        np.max(np.abs(a - b))
    )

# 13. Đọc bảng tổng hợp đã lưu
bang_tong_luu = pd.read_csv(
    THU_MUC / "ket_qua_danh_gia_test.csv"
)

assert len(bang_tong_luu) == 3
assert bang_tong_luu["phuong_phap"].is_unique

doi_chieu_tong = bang_tong_tinh_lai.merge(
    bang_tong_luu,
    on="phuong_phap",
    how="outer",
    suffixes=("_tinh_lai", "_da_luu"),
    indicator=True,
    validate="one_to_one"
)

assert (
    doi_chieu_tong["_merge"] == "both"
).all()

for chi_so in COT_CHI_SO:

    np.testing.assert_allclose(
        doi_chieu_tong[
            f"{chi_so}_tinh_lai"
        ].to_numpy(dtype=np.float64),
        doi_chieu_tong[
            f"{chi_so}_da_luu"
        ].to_numpy(dtype=np.float64),
        atol=1e-12,
        rtol=0
    )

assert (
    doi_chieu_tong["so_nguoi_dung_tinh_lai"]
    == doi_chieu_tong["so_nguoi_dung_da_luu"]
).all()

# 14. Kiểm tra giá trị tham chiếu
gia_tri_tham_chieu = {
    "Most Popular": (
        0.085946, 0.361182, 0.280836
    ),
    "Rule-Based": (
        0.013512, 0.046078, 0.031336
    ),
    "LightGBM Ranker": (
        0.088815, 0.372462, 0.288915
    )
}

for dong in bang_tong_tinh_lai.itertuples(index=False):

    ky_vong = np.array(
        gia_tri_tham_chieu[dong.phuong_phap]
    )

    thuc_te = np.array([
        dong.precision10,
        dong.recall10,
        dong.ndcg10
    ])

    np.testing.assert_allclose(
        thuc_te,
        ky_vong,
        atol=1e-6,
        rtol=0
    )

# 15. Hiển thị kết quả
print("\n===== KIỂM TOÁN BƯỚC 14.1 =====")

print("Số người dùng:", len(nguoi_dung))
print("Ground Truth tích cực:", int(so_gt.sum()))
print(
    "Số dòng kết quả từng người:",
    len(bang_nguoi_tinh_lai)
)

print("\n===== KẾT QUẢ TÍNH LẠI =====")

print(
    bang_tong_tinh_lai.to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)

print("\n===== SAI LỆCH LỚN NHẤT =====")

for ten, gia_tri in sai_lech_max.items():
    print(f"{ten}: {gia_tri:.12g}")

print("\n===== KẾT QUẢ KIỂM TOÁN 14.1 =====")
print("Cùng 3.138 người dùng Test: ĐẠT")
print("Top-10 từng người dùng: ĐẠT")
print("Precision@10: KHỚP")
print("Recall@10: KHỚP")
print("NDCG@10: KHỚP")
print("Kết quả từng người dùng: KHỚP")
print("Bảng tổng hợp đã lưu: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 8
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 14.2 – TÍNH COVERAGE@10 TRÊN TEST
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Nạp công thức đã làm sạch
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

# 2. Xác định thời điểm bắt đầu Test
test = pd.read_csv(
    thu_muc / "test.csv",
    usecols=["ngay_danh_gia"]
)

moc_test = pd.to_datetime(
    test["ngay_danh_gia"],
    utc=True
).min()

del test

# 3. Danh mục công thức đã tồn tại trước Test
ngay_dang = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True
)

danh_muc_test = set(
    cong_thuc.loc[
        ngay_dang <= moc_test,
        "ma_cong_thuc"
    ]
)

so_cong_thuc_du_dieu_kien = len(danh_muc_test)

assert so_cong_thuc_du_dieu_kien > 0

print("Thời điểm bắt đầu Test:", moc_test)
print(
    "Số công thức đủ điều kiện:",
    so_cong_thuc_du_dieu_kien
)

# 4. Các phương pháp
cac_phuong_phap = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

ket_qua_coverage = []

# 5. Tính Coverage@10
for ten_phuong_phap, ten_file in cac_phuong_phap.items():

    top10 = pd.read_csv(
        thu_muc / ten_file,
        usecols=["ma_nguoi_dung", "ma_cong_thuc"]
    )

    assert len(top10) == 31_380
    assert top10["ma_nguoi_dung"].nunique() == 3_138

    cong_thuc_duoc_goi_y = set(
        top10["ma_cong_thuc"]
    )

    # Không được gợi ý công thức xuất hiện sau mốc Test
    cong_thuc_khong_hop_le = (
        cong_thuc_duoc_goi_y - danh_muc_test
    )

    assert len(cong_thuc_khong_hop_le) == 0, (
        f"{ten_phuong_phap}: Có công thức "
        "không đủ điều kiện tại mốc Test."
    )

    so_cong_thuc_khac_nhau = len(
        cong_thuc_duoc_goi_y
    )

    coverage10 = (
        so_cong_thuc_khac_nhau
        / so_cong_thuc_du_dieu_kien
    )

    ket_qua_coverage.append({
        "phuong_phap": ten_phuong_phap,
        "so_cong_thuc_duoc_goi_y": so_cong_thuc_khac_nhau,
        "so_cong_thuc_du_dieu_kien": so_cong_thuc_du_dieu_kien,
        "coverage10": coverage10
    })

# 6. Tổng hợp kết quả
bang_coverage = pd.DataFrame(
    ket_qua_coverage
)

# 7. Ghép vào bảng đánh giá Test
bang_danh_gia = pd.read_csv(
    thu_muc / "ket_qua_danh_gia_test.csv"
)

bang_tong_hop = bang_danh_gia.merge(
    bang_coverage,
    on="phuong_phap",
    how="inner",
    validate="one_to_one"
)

assert len(bang_tong_hop) == 3

# 8. Lưu kết quả
bang_coverage.to_csv(
    thu_muc / "ket_qua_coverage_test.csv",
    index=False,
    encoding="utf-8-sig"
)

bang_tong_hop.to_csv(
    thu_muc / "ket_qua_danh_gia_day_du_test.csv",
    index=False,
    encoding="utf-8-sig"
)

# 9. Hiển thị
print("\n===== COVERAGE@10 =====")
print(
    bang_coverage.round(6).to_string(index=False)
)

print("\n===== KẾT QUẢ ĐÁNH GIÁ ĐẦY ĐỦ =====")
print(
    bang_tong_hop[
        [
            "phuong_phap",
            "precision10",
            "recall10",
            "ndcg10",
            "coverage10"
        ]
    ].round(6).to_string(index=False)
)

print("\nKiểm tra: ĐẠT")
print("===== HOÀN THÀNH BƯỚC 14.2 =====")


#### CELL 9

# =====================================================
# KIỂM TOÁN BƯỚC 14.2 – COVERAGE@10 TEST
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

CAC_PHUONG_PHAP = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

# 1. Xác định danh mục hợp lệ tại mốc Test
cong_thuc = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

test = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=["ngay_danh_gia"]
)

assert len(cong_thuc) == 447046
assert cong_thuc["ma_cong_thuc"].is_unique
assert len(test) == 179059

moc_test = pd.to_datetime(
    test["ngay_danh_gia"],
    utc=True,
    errors="raise"
).min()

ngay_dang = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True,
    errors="raise"
)

danh_muc = np.unique(
    cong_thuc.loc[
        ngay_dang.le(moc_test),
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)
)

so_cong_thuc_hop_le = len(danh_muc)

assert so_cong_thuc_hop_le == 409544

print("===== DANH MỤC TEST =====")
print("Mốc Test:", moc_test)
print("Công thức đủ điều kiện:", so_cong_thuc_hop_le)

# 2. Tính lại Coverage độc lập
ket_qua = []
tap_nguoi_chung = None

for ten, ten_file in CAC_PHUONG_PHAP.items():

    top = pd.read_csv(
        THU_MUC / ten_file,
        usecols=[
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "thu_hang"
        ]
    )

    assert len(top) == 31380

    assert not top.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    assert not top.duplicated(
        ["ma_nguoi_dung", "thu_hang"]
    ).any()

    # Đúng 10 công thức cho mỗi người dùng
    dem = top.groupby("ma_nguoi_dung").agg(
        so_goi_y=("ma_cong_thuc", "size"),
        hang_min=("thu_hang", "min"),
        hang_max=("thu_hang", "max")
    )

    assert len(dem) == 3138
    assert (dem["so_goi_y"] == 10).all()
    assert (dem["hang_min"] == 1).all()
    assert (dem["hang_max"] == 10).all()

    nguoi_hien_tai = set(
        top["ma_nguoi_dung"].unique()
    )

    if tap_nguoi_chung is None:
        tap_nguoi_chung = nguoi_hien_tai
    else:
        assert nguoi_hien_tai == tap_nguoi_chung

    # Tính số công thức khác nhau bằng NumPy
    ma_ct_khac_nhau = np.unique(
        top["ma_cong_thuc"].to_numpy(
            dtype=np.int64
        )
    )

    # Kiểm tra toàn bộ công thức đều hợp lệ
    ct_khong_hop_le = np.setdiff1d(
        ma_ct_khac_nhau,
        danh_muc,
        assume_unique=True
    )

    assert len(ct_khong_hop_le) == 0, (
        f"{ten} có công thức chưa xuất hiện tại mốc Test"
    )

    so_ct_duoc_goi_y = len(
        ma_ct_khac_nhau
    )

    coverage = (
        so_ct_duoc_goi_y
        / so_cong_thuc_hop_le
    )

    ket_qua.append({
        "phuong_phap": ten,
        "so_cong_thuc_duoc_goi_y": so_ct_duoc_goi_y,
        "so_cong_thuc_du_dieu_kien": so_cong_thuc_hop_le,
        "coverage10": coverage
    })

    print(
        f"{ten}: "
        f"{so_ct_duoc_goi_y:,} công thức khác nhau, "
        f"Coverage@10={coverage:.10f}"
    )

bang_tinh_lai = pd.DataFrame(
    ket_qua
)

# 3. Kiểm tra giá trị tham chiếu
tham_chieu = {
    "Most Popular": 5682,
    "Rule-Based": 23304,
    "LightGBM Ranker": 6415
}

for dong in bang_tinh_lai.itertuples(index=False):
    assert dong.so_cong_thuc_duoc_goi_y == (
        tham_chieu[dong.phuong_phap]
    )

# 4. Đối chiếu file Coverage đã lưu
bang_da_luu = pd.read_csv(
    THU_MUC / "ket_qua_coverage_test.csv"
)

cot_coverage = [
    "so_cong_thuc_duoc_goi_y",
    "so_cong_thuc_du_dieu_kien",
    "coverage10"
]

doi_chieu = bang_tinh_lai.merge(
    bang_da_luu,
    on="phuong_phap",
    how="outer",
    suffixes=("_tinh_lai", "_da_luu"),
    indicator=True,
    validate="one_to_one"
)

assert len(doi_chieu) == 3

assert (
    doi_chieu["_merge"] == "both"
).all()

for cot in cot_coverage:

    a = doi_chieu[
        f"{cot}_tinh_lai"
    ].to_numpy(dtype=np.float64)

    b = doi_chieu[
        f"{cot}_da_luu"
    ].to_numpy(dtype=np.float64)

    np.testing.assert_allclose(
        a,
        b,
        atol=1e-12,
        rtol=0
    )

# 5. Đối chiếu bảng đánh giá đầy đủ
danh_gia = pd.read_csv(
    THU_MUC / "ket_qua_danh_gia_test.csv"
)

day_du_luu = pd.read_csv(
    THU_MUC / "ket_qua_danh_gia_day_du_test.csv"
)

day_du_tinh_lai = danh_gia.merge(
    bang_tinh_lai,
    on="phuong_phap",
    how="inner",
    validate="one_to_one"
)

assert len(day_du_tinh_lai) == 3
assert len(day_du_luu) == 3

assert set(day_du_tinh_lai.columns) == set(
    day_du_luu.columns
)

a = (
    day_du_tinh_lai
    .set_index("phuong_phap")
    .sort_index()
)

b = (
    day_du_luu
    .set_index("phuong_phap")
    .sort_index()
)

np.testing.assert_array_equal(
    a.index.to_numpy(),
    b.index.to_numpy()
)

for cot in a.columns:

    np.testing.assert_allclose(
        a[cot].to_numpy(dtype=np.float64),
        b[cot].to_numpy(dtype=np.float64),
        atol=1e-12,
        rtol=0
    )

# 6. Hiển thị kết quả
print("\n===== KIỂM TOÁN BƯỚC 14.2 =====")

print("Người dùng Test:", len(tap_nguoi_chung))
print("Mẫu số Coverage:", so_cong_thuc_hop_le)

print("\n===== COVERAGE@10 TÍNH LẠI =====")

print(
    bang_tinh_lai.to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)

print("\n===== KẾT QUẢ KIỂM TOÁN 14.2 =====")
print("Cùng 3.138 người dùng Test: ĐẠT")
print("Top-10 từng người dùng: ĐẠT")
print("Danh mục công thức tại mốc Test: ĐẠT")
print("Coverage@10: KHỚP")
print("File kết quả Coverage: KHỚP")
print("File đánh giá đầy đủ: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 12
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 14.3 – KIỂM ĐỊNH PAIRED BOOTSTRAP
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

du_lieu = pd.read_csv(
    thu_muc / "ket_qua_danh_gia_tung_nguoi_test.csv"
)

cac_chi_so = [
    "precision10",
    "recall10",
    "ndcg10"
]

cac_cap_so_sanh = [
    ("LightGBM Ranker", "Most Popular"),
    ("LightGBM Ranker", "Rule-Based"),
    ("Most Popular", "Rule-Based")
]

SO_LAN_BOOTSTRAP = 5000
KICH_THUOC_KHOI = 250
rng = np.random.default_rng(42)

# 1. Kiểm tra tính toàn vẹn
assert not du_lieu.duplicated(
    ["ma_nguoi_dung", "phuong_phap"]
).any()

assert du_lieu["ma_nguoi_dung"].nunique() == 3138
assert len(du_lieu) == 3138 * 3

ket_qua = []

# 2. Kiểm định từng chỉ số và cặp phương pháp
for chi_so in cac_chi_so:

    bang = du_lieu.pivot(
        index="ma_nguoi_dung",
        columns="phuong_phap",
        values=chi_so
    ).sort_index()

    assert not bang.isna().any().any()

    for phuong_phap_a, phuong_phap_b in cac_cap_so_sanh:

        # Hiệu số theo cùng người dùng
        hieu_so = (
            bang[phuong_phap_a].to_numpy()
            - bang[phuong_phap_b].to_numpy()
        )

        n = len(hieu_so)
        chenhlech_trung_binh = float(
            hieu_so.mean()
        )

        # Phân phối bootstrap của hiệu số trung bình
        mau_bootstrap = np.empty(
            SO_LAN_BOOTSTRAP,
            dtype=np.float64
        )

        vi_tri = 0

        while vi_tri < SO_LAN_BOOTSTRAP:

            so_lan = min(
                KICH_THUOC_KHOI,
                SO_LAN_BOOTSTRAP - vi_tri
            )

            chi_so_lay_mau = rng.integers(
                0,
                n,
                size=(so_lan, n)
            )

            mau_bootstrap[
                vi_tri:vi_tri + so_lan
            ] = hieu_so[
                chi_so_lay_mau
            ].mean(axis=1)

            vi_tri += so_lan

        ci_duoi, ci_tren = np.quantile(
            mau_bootstrap,
            [0.025, 0.975]
        )

        # Tỷ lệ mẫu bootstrap ở hai phía của 0.
        # Đây là thước đo bootstrap mô tả,
        # không phải p-value của kiểm định hoán vị.
        ty_le_khong_duong = np.mean(
            mau_bootstrap <= 0
        )

        ty_le_khong_am = np.mean(
            mau_bootstrap >= 0
        )

        p_bootstrap_xap_xi = min(
            1.0,
            2 * min(
                ty_le_khong_duong,
                ty_le_khong_am
            )
        )

        ket_qua.append({
            "chi_so": chi_so,
            "phuong_phap_a": phuong_phap_a,
            "phuong_phap_b": phuong_phap_b,
            "chenh_lech_trung_binh": chenhlech_trung_binh,
            "ci95_duoi": ci_duoi,
            "ci95_tren": ci_tren,
            "p_bootstrap_xap_xi": p_bootstrap_xap_xi,
            "ci95_chua_0": bool(
                ci_duoi <= 0 <= ci_tren
            )
        })

# 3. Tổng hợp
bang_ket_qua = pd.DataFrame(
    ket_qua
)

# 4. Lưu kết quả
duong_dan_ra = (
    thu_muc / "kiem_dinh_bootstrap_test.csv"
)

bang_ket_qua.to_csv(
    duong_dan_ra,
    index=False,
    encoding="utf-8-sig"
)

# 5. Hiển thị
print("\n===== PAIRED BOOTSTRAP – 95% CI =====")
print(
    bang_ket_qua.round(6).to_string(
        index=False
    )
)

print("\nSố người dùng:", 3138)
print("Số lần bootstrap:", SO_LAN_BOOTSTRAP)
print("Đã lưu:", duong_dan_ra)
print("===== HOÀN THÀNH BƯỚC 14.3 =====")


#### CELL 13
# ==================================================
# KIỂM TOÁN BƯỚC 14.3 – PAIRED BOOTSTRAP
# 5.000 LẦN LẤY MẪU, 9 PHÉP SO SÁNH
#
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

CAC_CHI_SO = [
    "precision10",
    "recall10",
    "ndcg10"
]

CAC_CAP = [
    ("LightGBM Ranker", "Most Popular"),
    ("LightGBM Ranker", "Rule-Based"),
    ("Most Popular", "Rule-Based")
]

SO_LAN = 5000
KICH_THUOC_KHOI = 250
SEED = 42

# ==================================================
# 1. ĐỌC KẾT QUẢ TỪNG NGƯỜI DÙNG
# ==================================================

du_lieu = pd.read_csv(
    THU_MUC / "ket_qua_danh_gia_tung_nguoi_test.csv"
)

assert len(du_lieu) == 9414

assert not du_lieu.duplicated(
    ["ma_nguoi_dung", "phuong_phap"]
).any()

assert du_lieu["ma_nguoi_dung"].nunique() == 3138

assert set(du_lieu["phuong_phap"]) == {
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
}

assert (
    du_lieu.groupby("ma_nguoi_dung")[
        "phuong_phap"
    ].nunique() == 3
).all()

assert np.isfinite(
    du_lieu[CAC_CHI_SO].to_numpy(
        dtype=np.float64
    )
).all()

# ==================================================
# 2. TÁI LẬP PAIRED BOOTSTRAP
# ==================================================

rng_kt = np.random.default_rng(SEED)

ket_qua_kt = []

for chi_so in CAC_CHI_SO:

    # Các phương pháp được căn theo cùng mã người dùng
    bang = (
        du_lieu.pivot(
            index="ma_nguoi_dung",
            columns="phuong_phap",
            values=chi_so
        )
        .sort_index()
    )

    assert bang.shape == (3138, 3)
    assert not bang.isna().any().any()

    for a, b in CAC_CAP:

        hieu_so = (
            bang[a].to_numpy(dtype=np.float64)
            - bang[b].to_numpy(dtype=np.float64)
        )

        n = len(hieu_so)

        assert n == 3138

        chenh_lech_tb = float(
            np.mean(hieu_so)
        )

        # Kiểm tra hiệu trung bình ghép cặp
        np.testing.assert_allclose(
            chenh_lech_tb,
            float(bang[a].mean() - bang[b].mean()),
            rtol=0,
            atol=1e-12
        )

        # Phân phối Bootstrap của hiệu trung bình
        bootstrap = np.empty(
            SO_LAN,
            dtype=np.float64
        )

        for bat_dau in range(
            0, SO_LAN, KICH_THUOC_KHOI
        ):

            so_lan_khoi = min(
                KICH_THUOC_KHOI,
                SO_LAN - bat_dau
            )

            # Cùng một mẫu chỉ số cho cả A và B
            # thông qua vector hiệu theo người dùng.
            chi_so_mau = rng_kt.integers(
                low=0,
                high=n,
                size=(so_lan_khoi, n)
            )

            bootstrap[
                bat_dau:bat_dau + so_lan_khoi
            ] = (
                hieu_so[chi_so_mau]
                .mean(axis=1)
            )

        # Khoảng tin cậy percentile 95%
        ci_duoi, ci_tren = np.quantile(
            bootstrap,
            [0.025, 0.975]
        )

        # Tỷ lệ Bootstrap nằm hai phía của 0
        ty_le_le_0 = float(
            np.mean(bootstrap <= 0)
        )

        ty_le_ge_0 = float(
            np.mean(bootstrap >= 0)
        )

        # Chỉ số mô tả Bootstrap trong mã gốc
        p_xap_xi = min(
            1.0,
            2.0 * min(
                ty_le_le_0,
                ty_le_ge_0
            )
        )

        chua_0 = bool(
            ci_duoi <= 0 <= ci_tren
        )

        ket_qua_kt.append({
            "chi_so": chi_so,
            "phuong_phap_a": a,
            "phuong_phap_b": b,
            "chenh_lech_trung_binh":
                chenh_lech_tb,
            "ci95_duoi": float(ci_duoi),
            "ci95_tren": float(ci_tren),
            "p_bootstrap_xap_xi":
                float(p_xap_xi),
            "ci95_chua_0": chua_0
        })

bang_kt = pd.DataFrame(
    ket_qua_kt
)

assert len(bang_kt) == 9

# ==================================================
# 3. ĐỌC KẾT QUẢ BOOTSTRAP ĐÃ LƯU
# ==================================================

bang_luu = pd.read_csv(
    THU_MUC / "kiem_dinh_bootstrap_test.csv"
)

COT_KHOA = [
    "chi_so",
    "phuong_phap_a",
    "phuong_phap_b"
]

COT_SO = [
    "chenh_lech_trung_binh",
    "ci95_duoi",
    "ci95_tren",
    "p_bootstrap_xap_xi"
]

assert len(bang_luu) == 9

assert not bang_luu.duplicated(
    COT_KHOA
).any()

assert set(bang_luu.columns) == set(
    COT_KHOA
    + COT_SO
    + ["ci95_chua_0"]
)

# ==================================================
# 4. ĐỐI CHIẾU ĐỘC LẬP TỪNG PHÉP SO SÁNH
# ==================================================

doi_chieu = bang_kt.merge(
    bang_luu,
    on=COT_KHOA,
    how="outer",
    indicator=True,
    suffixes=("_tinh_lai", "_da_luu"),
    validate="one_to_one"
)

assert len(doi_chieu) == 9

assert (
    doi_chieu["_merge"] == "both"
).all()

sai_lech_max = {}

for cot in COT_SO:

    tinh_lai = doi_chieu[
        f"{cot}_tinh_lai"
    ].to_numpy(dtype=np.float64)

    da_luu = doi_chieu[
        f"{cot}_da_luu"
    ].to_numpy(dtype=np.float64)

    np.testing.assert_allclose(
        tinh_lai,
        da_luu,
        rtol=0,
        atol=1e-12
    )

    sai_lech_max[cot] = float(
        np.max(
            np.abs(tinh_lai - da_luu)
        )
    )

# So sánh điều kiện khoảng tin cậy chứa 0
chua_0_luu = (
    doi_chieu[
        "ci95_chua_0_da_luu"
    ]
    .astype(str)
    .str.lower()
)

assert chua_0_luu.isin(
    ["true", "false"]
).all()

chua_0_luu = (
    chua_0_luu == "true"
).to_numpy()

chua_0_tinh_lai = doi_chieu[
    "ci95_chua_0_tinh_lai"
].to_numpy(dtype=bool)

np.testing.assert_array_equal(
    chua_0_tinh_lai,
    chua_0_luu
)

# ==================================================
# 5. KIỂM TRA KẾT QUẢ
# ==================================================

assert (
    bang_kt["chenh_lech_trung_binh"] > 0
).all()

assert (
    bang_kt["ci95_duoi"] > 0
).all()

assert (
    bang_kt["ci95_tren"] > 0
).all()

assert not bang_kt[
    "ci95_chua_0"
].any()

# ==================================================
# 6. HIỂN THỊ
# ==================================================

print("===== KIỂM TOÁN BƯỚC 14.3 =====")

print("Số người dùng:", 3138)
print("Số lần Bootstrap:", SO_LAN)
print("Seed:", SEED)
print("Số phép so sánh:", len(bang_kt))

print("\n===== KẾT QUẢ PAIRED BOOTSTRAP =====")

print(
    bang_kt.to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)

print("\n===== SAI LỆCH VỚI FILE ĐÃ LƯU =====")

for cot, gia_tri in sai_lech_max.items():

    print(
        f"{cot}: {gia_tri:.12g}"
    )

print("\n===== ĐÁNH GIÁ KHOẢNG TIN CẬY =====")

print(
    "Số khoảng tin cậy chứa 0:",
    int(
        bang_kt["ci95_chua_0"].sum()
    )
)

print(
    "Số khoảng tin cậy không chứa 0:",
    int(
        (~bang_kt["ci95_chua_0"]).sum()
    )
)

print("\n===== KẾT QUẢ KIỂM TOÁN 14.3 =====")

print("Ghép cặp theo người dùng: ĐẠT")
print("5.000 mẫu Bootstrap: KHỚP")
print("Cả 9 phép so sánh: KHỚP")
print("Chênh lệch trung bình: KHỚP")
print("Khoảng tin cậy 95%: KHỚP")
print("Chỉ số Bootstrap mô tả: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 15
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 14.4 – BẢNG TỔNG HỢP CHO BÀI BÁO
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Nạp kết quả đánh giá
danh_gia = pd.read_csv(
    thu_muc / "ket_qua_danh_gia_day_du_test.csv"
)

bootstrap = pd.read_csv(
    thu_muc / "kiem_dinh_bootstrap_test.csv"
)

# 2. Tạo bảng kết quả chính
cac_cot = [
    "phuong_phap",
    "precision10",
    "recall10",
    "ndcg10",
    "coverage10",
    "so_cong_thuc_duoc_goi_y"
]

bang_bao_cao = danh_gia[cac_cot].copy()

bang_bao_cao = bang_bao_cao.rename(
    columns={
        "phuong_phap": "Phương pháp",
        "precision10": "Precision@10",
        "recall10": "Recall@10",
        "ndcg10": "NDCG@10",
        "coverage10": "Coverage@10",
        "so_cong_thuc_duoc_goi_y": "Số công thức được gợi ý"
    }
)

# 3. Mức cải thiện tương đối so với Most Popular
bang_theo_phuong_phap = danh_gia.set_index(
    "phuong_phap"
)

lightgbm = bang_theo_phuong_phap.loc[
    "LightGBM Ranker"
]

most_popular = bang_theo_phuong_phap.loc[
    "Most Popular"
]

cac_chi_so = [
    "precision10",
    "recall10",
    "ndcg10"
]

muc_cai_thien = []

for chi_so in cac_chi_so:
    muc_tang = (
        (
            lightgbm[chi_so]
            - most_popular[chi_so]
        )
        / most_popular[chi_so]
        * 100
    )

    muc_cai_thien.append({
        "chi_so": chi_so,
        "cai_thien_tuong_doi_phan_tram": muc_tang
    })

bang_cai_thien = pd.DataFrame(
    muc_cai_thien
)

# 4. Lấy khoảng tin cậy cho LightGBM vs Most Popular
bang_ci = bootstrap.loc[
    (
        bootstrap["phuong_phap_a"]
        == "LightGBM Ranker"
    )
    &
    (
        bootstrap["phuong_phap_b"]
        == "Most Popular"
    ),
    [
        "chi_so",
        "chenh_lech_trung_binh",
        "ci95_duoi",
        "ci95_tren"
    ]
].copy()

assert len(bang_ci) == 3

# 5. Lưu ba bảng phục vụ viết bài
bang_bao_cao.to_csv(
    thu_muc / "bang_ket_qua_bai_bao.csv",
    index=False,
    encoding="utf-8-sig"
)

bang_cai_thien.to_csv(
    thu_muc / "bang_cai_thien_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

bang_ci.to_csv(
    thu_muc / "bang_khoang_tin_cay_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

# 6. In kết quả
print("\n===== BẢNG KẾT QUẢ BÀI BÁO =====")
print(
    bang_bao_cao.round(6).to_string(
        index=False
    )
)

print("\n===== CẢI THIỆN LIGHTGBM SO VỚI MOST POPULAR =====")
print(
    bang_cai_thien.round(4).to_string(
        index=False
    )
)

print("\n===== KHOẢNG TIN CẬY BOOTSTRAP 95% =====")
print(
    bang_ci.round(6).to_string(
        index=False
    )
)

print("\nĐã lưu 3 bảng kết quả.")
print("===== HOÀN THÀNH BƯỚC 14.4 =====")


#### CELL 17
# =====================================================
# KIỂM TOÁN BƯỚC 14.4
# BA BẢNG KẾT QUẢ PHỤC VỤ BÀI BÁO
#
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

PHUONG_PHAP = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

CHI_SO = [
    "precision10",
    "recall10",
    "ndcg10"
]

# 1. Hàm đối chiếu bảng độc lập
def doi_chieu_bang(
    tinh_lai,
    da_luu,
    cot_khoa,
    cot_so
):
    assert set(tinh_lai.columns) == set(
        da_luu.columns
    )

    assert len(tinh_lai) == len(da_luu)

    assert not tinh_lai.duplicated(
        cot_khoa
    ).any()

    assert not da_luu.duplicated(
        cot_khoa
    ).any()

    a = (
        tinh_lai.sort_values(cot_khoa)
        .reset_index(drop=True)
    )

    b = (
        da_luu.sort_values(cot_khoa)
        .reset_index(drop=True)
    )

    for cot in cot_khoa:
        np.testing.assert_array_equal(
            a[cot].to_numpy(),
            b[cot].to_numpy()
        )

    sai_lech_max = {}

    for cot in cot_so:

        x = a[cot].to_numpy(
            dtype=np.float64
        )

        y = b[cot].to_numpy(
            dtype=np.float64
        )

        assert np.isfinite(x).all()
        assert np.isfinite(y).all()

        np.testing.assert_allclose(
            x, y,
            atol=1e-12,
            rtol=0
        )

        sai_lech_max[cot] = float(
            np.max(np.abs(x - y))
        )

    return sai_lech_max


# =====================================================
# 2. TÍNH LẠI CHỈ SỐ TỪ KẾT QUẢ TỪNG NGƯỜI
# =====================================================

tung_nguoi = pd.read_csv(
    THU_MUC
    / "ket_qua_danh_gia_tung_nguoi_test.csv"
)

assert len(tung_nguoi) == 9414

assert not tung_nguoi.duplicated(
    ["phuong_phap", "ma_nguoi_dung"]
).any()

assert set(
    tung_nguoi["phuong_phap"]
) == set(PHUONG_PHAP)

assert (
    tung_nguoi.groupby(
        "phuong_phap"
    )["ma_nguoi_dung"].nunique() == 3138
).all()

tap_nguoi = set(
    tung_nguoi.loc[
        tung_nguoi["phuong_phap"]
        == "Most Popular",
        "ma_nguoi_dung"
    ]
)

for ten in PHUONG_PHAP:

    nguoi = set(
        tung_nguoi.loc[
            tung_nguoi["phuong_phap"] == ten,
            "ma_nguoi_dung"
        ]
    )

    assert nguoi == tap_nguoi

trung_binh = (
    tung_nguoi.groupby(
        "phuong_phap"
    )[CHI_SO]
    .mean()
    .reindex(list(PHUONG_PHAP))
)

assert not trung_binh.isna().any().any()


# =====================================================
# 3. TÍNH LẠI COVERAGE TỪ TOP-10 VÀ DANH MỤC
# =====================================================

ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

test = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=["ngay_danh_gia"]
)

moc_test = pd.to_datetime(
    test["ngay_danh_gia"],
    utc=True,
    errors="raise"
).min()

ngay_dang = pd.to_datetime(
    ct["ngay_dang"],
    utc=True,
    errors="raise"
)

danh_muc_hop_le = set(
    ct.loc[
        ngay_dang.le(moc_test),
        "ma_cong_thuc"
    ].astype(np.int64)
)

mau_so = len(danh_muc_hop_le)

assert mau_so == 409544

so_cong_thuc = {}

for ten, file_top in PHUONG_PHAP.items():

    top = pd.read_csv(
        THU_MUC / file_top,
        usecols=[
            "ma_nguoi_dung",
            "ma_cong_thuc"
        ]
    )

    assert len(top) == 31380

    assert set(
        top["ma_nguoi_dung"]
    ) == tap_nguoi

    assert (
        top.groupby("ma_nguoi_dung")
        .size() == 10
    ).all()

    assert not top.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    tap_ct = set(
        top["ma_cong_thuc"].astype(np.int64)
    )

    assert tap_ct.issubset(
        danh_muc_hop_le
    )

    so_cong_thuc[ten] = len(tap_ct)


# =====================================================
# 4. DỰNG LẠI BẢNG KẾT QUẢ CHÍNH
# =====================================================

bang_chinh = (
    trung_binh.reset_index()
    .rename(columns={
        "phuong_phap": "Phương pháp",
        "precision10": "Precision@10",
        "recall10": "Recall@10",
        "ndcg10": "NDCG@10"
    })
)

bang_chinh["Coverage@10"] = (
    bang_chinh["Phương pháp"]
    .map(
        lambda ten:
        so_cong_thuc[ten] / mau_so
    )
)

bang_chinh["Số công thức được gợi ý"] = (
    bang_chinh["Phương pháp"]
    .map(so_cong_thuc)
)

cot_chinh = [
    "Phương pháp",
    "Precision@10",
    "Recall@10",
    "NDCG@10",
    "Coverage@10",
    "Số công thức được gợi ý"
]

bang_chinh = bang_chinh[cot_chinh]

bang_chinh_luu = pd.read_csv(
    THU_MUC / "bang_ket_qua_bai_bao.csv"
)

sai_chinh = doi_chieu_bang(
    bang_chinh,
    bang_chinh_luu,
    ["Phương pháp"],
    cot_chinh[1:]
)


# =====================================================
# 5. TÍNH LẠI CẢI THIỆN TƯƠNG ĐỐI
# =====================================================

lgbm = trung_binh.loc[
    "LightGBM Ranker"
]

baseline = trung_binh.loc[
    "Most Popular"
]

assert (baseline > 0).all()

ty_le = (
    (lgbm - baseline)
    / baseline * 100
)

bang_cai_thien = pd.DataFrame({
    "chi_so": CHI_SO,
    "cai_thien_tuong_doi_phan_tram":
        ty_le.reindex(CHI_SO).to_numpy()
})

bang_cai_thien_luu = pd.read_csv(
    THU_MUC / "bang_cai_thien_lightgbm.csv"
)

sai_cai_thien = doi_chieu_bang(
    bang_cai_thien,
    bang_cai_thien_luu,
    ["chi_so"],
    ["cai_thien_tuong_doi_phan_tram"]
)


# =====================================================
# 6. ĐỐI CHIẾU KHOẢNG TIN CẬY BOOTSTRAP
# =====================================================

bootstrap = pd.read_csv(
    THU_MUC / "kiem_dinh_bootstrap_test.csv"
)

assert len(bootstrap) == 9

bang_ci = bootstrap.loc[
    bootstrap["phuong_phap_a"].eq(
        "LightGBM Ranker"
    )
    &
    bootstrap["phuong_phap_b"].eq(
        "Most Popular"
    ),
    [
        "chi_so",
        "chenh_lech_trung_binh",
        "ci95_duoi",
        "ci95_tren"
    ]
].copy()

assert len(bang_ci) == 3
assert bang_ci["chi_so"].is_unique

bang_ci = (
    bang_ci.set_index("chi_so")
    .loc[CHI_SO]
    .reset_index()
)

# Đối chiếu hiệu trung bình với kết quả từng người
for dong in bang_ci.itertuples(index=False):

    hieu = float(
        lgbm[dong.chi_so]
        - baseline[dong.chi_so]
    )

    np.testing.assert_allclose(
        hieu,
        dong.chenh_lech_trung_binh,
        atol=1e-12,
        rtol=0
    )

    assert (
        dong.ci95_duoi
        <= dong.chenh_lech_trung_binh
        <= dong.ci95_tren
    )

    assert dong.ci95_duoi > 0

bang_ci_luu = pd.read_csv(
    THU_MUC / "bang_khoang_tin_cay_lightgbm.csv"
)

sai_ci = doi_chieu_bang(
    bang_ci,
    bang_ci_luu,
    ["chi_so"],
    [
        "chenh_lech_trung_binh",
        "ci95_duoi",
        "ci95_tren"
    ]
)


# =====================================================
# 7. ĐỐI CHIẾU BẢNG ĐÁNH GIÁ ĐẦY ĐỦ
# =====================================================

day_du = pd.read_csv(
    THU_MUC
    / "ket_qua_danh_gia_day_du_test.csv"
)

assert len(day_du) == 3

for ten in PHUONG_PHAP:

    dong = day_du.loc[
        day_du["phuong_phap"] == ten
    ]

    assert len(dong) == 1

    for cot in CHI_SO:

        np.testing.assert_allclose(
            float(dong.iloc[0][cot]),
            float(trung_binh.loc[ten, cot]),
            atol=1e-12,
            rtol=0
        )

    assert int(
        dong.iloc[0]["so_nguoi_dung"]
    ) == 3138

    assert int(
        dong.iloc[0]["so_cong_thuc_duoc_goi_y"]
    ) == so_cong_thuc[ten]

    assert int(
        dong.iloc[0]["so_cong_thuc_du_dieu_kien"]
    ) == mau_so

    np.testing.assert_allclose(
        float(dong.iloc[0]["coverage10"]),
        so_cong_thuc[ten] / mau_so,
        atol=1e-12,
        rtol=0
    )


# =====================================================
# 8. HIỂN THỊ KẾT QUẢ
# =====================================================

print("===== KIỂM TOÁN BƯỚC 14.4 =====")

print("Số người dùng Test:", len(tap_nguoi))
print("Số phương pháp:", len(PHUONG_PHAP))
print("Mẫu số Coverage:", mau_so)

print("\n===== BẢNG KẾT QUẢ BÀI BÁO =====")

print(
    bang_chinh.to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)

print("\n===== CẢI THIỆN LIGHTGBM SO VỚI BASELINE =====")

print(
    bang_cai_thien.to_string(
        index=False,
        float_format=lambda x: f"{x:.6f}"
    )
)

print("\n===== KHOẢNG TIN CẬY BOOTSTRAP 95% =====")

print(
    bang_ci.to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)

print("\n===== SAI LỆCH LỚN NHẤT =====")

print(
    "Bảng kết quả chính:",
    max(sai_chinh.values())
)

print(
    "Bảng cải thiện tương đối:",
    max(sai_cai_thien.values())
)

print(
    "Bảng khoảng tin cậy:",
    max(sai_ci.values())
)

print("\n===== KẾT QUẢ KIỂM TOÁN 14.4 =====")

print("Bảng kết quả bài báo: KHỚP")
print("Cải thiện LightGBM so với Baseline: KHỚP")
print("Khoảng tin cậy Bootstrap 95%: KHỚP")
print("Bảng đánh giá đầy đủ: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 19

# ==================================================
# BƯỚC 15.1 - BENCHMARK PROCESSING TIME TEST
# 3 PHƯƠNG PHÁP - CÙNG 3.149.006 ỨNG VIÊN
#
# ==================================================

import gc
import time
import joblib
import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

CAC_PHUONG_PHAP = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

FILE_TOP10 = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

SO_LAN_DO = 3

# ==================================================
# 1. NẠP DỮ LIỆU NGOÀI PHẠM VI ĐO
# ==================================================

du_lieu = pd.read_csv(
    THU_MUC / "dac_trung_test_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc"
    ] + COT_DAC_TRUNG,
    dtype={
        "ma_nguoi_dung": np.int64,
        "ma_cong_thuc": np.int64,
        **{
            cot: np.float32
            for cot in COT_DAC_TRUNG
        }
    }
)

assert len(du_lieu) == 3149006

ma_nguoi = du_lieu[
    "ma_nguoi_dung"
].to_numpy(dtype=np.int64)

ma_cong_thuc = du_lieu[
    "ma_cong_thuc"
].to_numpy(dtype=np.int64)

X_test = du_lieu[
    COT_DAC_TRUNG
].to_numpy(dtype=np.float32)

assert X_test.shape == (3149006, 5)
assert np.isfinite(X_test).all()

assert len(np.unique(ma_nguoi)) == 3138

# Độ phổ biến trước Test
pho_bien = pd.read_csv(
    THU_MUC / "do_pho_bien_test.csv",
    usecols=[
        "ma_cong_thuc",
        "diem_pho_bien"
    ]
)

assert pho_bien[
    "ma_cong_thuc"
].is_unique

pho_bien = pho_bien.set_index(
    "ma_cong_thuc"
)["diem_pho_bien"]

# Trọng số Rule-Based đã chọn trên Validation
w = pd.read_csv(
    THU_MUC / "trong_so_rule_based_tot_nhat.csv"
).iloc[0]

w_ing = float(w["w_nguyen_lieu"])
w_time = float(w["w_thoi_gian"])
w_nutri = float(w["w_dinh_duong"])

assert np.isclose(
    w_ing + w_time + w_nutri, 1.0
)

# Mô hình LightGBM đã chọn
# Chỉ load file do chính bạn tạo và tin cậy
model = joblib.load(
    THU_MUC / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

config = pd.read_csv(
    THU_MUC / "cau_hinh_lightgbm_tot_nhat.csv"
)

vong = int(
    config.loc[0, "vong_tot_nhat"]
)

assert vong == 95
assert model.booster_.num_trees() == 100
assert model.booster_.feature_name() == COT_DAC_TRUNG

# Top-10 gốc dùng để kiểm tra kết quả benchmark
top10_chuan = {}

for ten in CAC_PHUONG_PHAP:

    top = pd.read_csv(
        THU_MUC / FILE_TOP10[ten],
        usecols=[
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "thu_hang"
        ]
    )

    top = (
        top.sort_values(
            ["ma_nguoi_dung", "thu_hang"]
        )
        .reset_index(drop=True)
    )

    assert len(top) == 31380

    top10_chuan[ten] = top

print("===== DỮ LIỆU BENCHMARK =====")
print("Ứng viên Test:", len(du_lieu))
print("Người dùng:", len(np.unique(ma_nguoi)))
print("LightGBM boosting rounds:", vong)
print("Số lượt đo:", SO_LAN_DO)
print("Dữ liệu và mô hình đã nạp: ĐẠT")

# ==================================================
# 2. HÀM CHẤM ĐIỂM
# ==================================================

def cham_diem(ten):

    if ten == "Most Popular":

        return (
            pd.Series(ma_cong_thuc)
            .map(pho_bien)
            .fillna(0)
            .to_numpy(dtype=np.int32)
        )

    if ten == "Rule-Based":

        # Giữ phép tính tương tự pipeline gốc
        return (
            w_ing * du_lieu["diem_nguyen_lieu"]
            + w_time * du_lieu["diem_thoi_gian"]
            + w_nutri * du_lieu["diem_dinh_duong"]
        ).to_numpy()

    if ten == "LightGBM Ranker":

        return model.booster_.predict(
            X_test,
            num_iteration=vong
        )

    raise ValueError(
        f"Phương pháp không hợp lệ: {ten}"
    )

# ==================================================
# 3. HÀM XẾP HẠNG CHUNG CHO CẢ BA PHƯƠNG PHÁP
# ==================================================

def lay_top10_chung(diem):

    assert len(diem) == len(ma_nguoi)
    assert np.isfinite(diem).all()

    # 1. Người dùng tăng dần
    # 2. Điểm giảm dần
    # 3. Mã công thức tăng dần
    thu_tu = np.lexsort((
        ma_cong_thuc,
        -diem,
        ma_nguoi
    ))

    user_sorted = ma_nguoi[thu_tu]

    # Tìm điểm bắt đầu của từng người dùng
    bat_dau = np.r_[
        0,
        np.flatnonzero(
            user_sorted[1:] != user_sorted[:-1]
        ) + 1
    ]

    assert len(bat_dau) == 3138

    ket_thuc = np.r_[
        bat_dau[1:],
        len(thu_tu)
    ]

    assert np.all(
        ket_thuc - bat_dau >= 10
    )

    # Dữ liệu đã được sắp theo điểm,
    # vì vậy 10 dòng đầu mỗi nhóm là Top-10
    vi_tri = (
        bat_dau[:, None]
        + np.arange(10)[None, :]
    ).ravel()

    top_idx = thu_tu[vi_tri]

    assert len(top_idx) == 31380

    return top_idx

# ==================================================
# 4. ĐO THỜI GIAN
# ==================================================

ket_qua_do = []

for lan in range(SO_LAN_DO + 1):

    la_khoi_dong = (lan == 0)

    # Luân phiên thứ tự phương pháp,
    # hạn chế ảnh hưởng thứ tự thực thi
    dich = lan % len(CAC_PHUONG_PHAP)

    thu_tu_phuong_phap = (
        CAC_PHUONG_PHAP[dich:]
        + CAC_PHUONG_PHAP[:dich]
    )

    print(
        "\nLượt",
        "khởi động" if la_khoi_dong else lan
    )

    for ten in thu_tu_phuong_phap:

        gc.collect()

        t0 = time.perf_counter()

        diem = cham_diem(ten)

        t1 = time.perf_counter()

        top_idx = lay_top10_chung(diem)

        t2 = time.perf_counter()

        thoi_gian_cham_diem = t1 - t0
        thoi_gian_xep_hang = t2 - t1
        thoi_gian_tong = t2 - t0

        # Đối chiếu kết quả với Top-10 đã lưu
        # ngay trong lượt khởi động
        if la_khoi_dong:

            top_chuan = top10_chuan[ten]

            np.testing.assert_array_equal(
                ma_nguoi[top_idx],
                top_chuan[
                    "ma_nguoi_dung"
                ].to_numpy(dtype=np.int64)
            )

            np.testing.assert_array_equal(
                ma_cong_thuc[top_idx],
                top_chuan[
                    "ma_cong_thuc"
                ].to_numpy(dtype=np.int64)
            )

            print(
                f"{ten}: Top-10 KHỚP"
            )

        else:

            ket_qua_do.append({
                "phuong_phap": ten,
                "lan_do": lan,
                "cham_diem_giay": thoi_gian_cham_diem,
                "xep_hang_giay": thoi_gian_xep_hang,
                "tong_giay": thoi_gian_tong
            })

            print(
                f"{ten}: "
                f"chấm điểm={thoi_gian_cham_diem:.4f}s, "
                f"xếp hạng={thoi_gian_xep_hang:.4f}s, "
                f"tổng={thoi_gian_tong:.4f}s"
            )

        del diem, top_idx

# ==================================================
# 5. TỔNG HỢP KẾT QUẢ
# ==================================================

bang_do = pd.DataFrame(
    ket_qua_do
)

assert len(bang_do) == 9

assert (
    bang_do.groupby("phuong_phap")
    .size() == SO_LAN_DO
).all()

assert (
    bang_do[
        [
            "cham_diem_giay",
            "xep_hang_giay",
            "tong_giay"
        ]
    ] > 0
).all().all()

# Lấy trung vị của ba lần đo
bang_trung_vi = (
    bang_do.groupby("phuong_phap")[
        [
            "cham_diem_giay",
            "xep_hang_giay",
            "tong_giay"
        ]
    ]
    .median()
    .reindex(CAC_PHUONG_PHAP)
    .reset_index()
)

bang_trung_vi[
    "ung_vien_moi_giay"
] = (
    len(du_lieu)
    / bang_trung_vi["tong_giay"]
)

print("\n===== KẾT QUẢ BƯỚC 15.1 =====")

print("\nTHỜI GIAN TỪNG LẦN ĐO (GIÂY)")
print(
    bang_do.sort_values(
        ["lan_do", "phuong_phap"]
    ).round(4).to_string(index=False)
)

print("\nTHỜI GIAN TRUNG VỊ (GIÂY)")
print(
    bang_trung_vi.round(4).to_string(index=False)
)

print("\n===== KIỂM TRA =====")
print("Cùng tập ứng viên Test: ĐẠT")
print("Cùng quy tắc Top-10: ĐẠT")
print("Top-10 khớp file đã lưu: ĐẠT")
print("Không tính thời gian đọc dữ liệu: ĐẠT")
print("Không huấn luyện lại mô hình: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 21
# =====================================================
# BƯỚC 15.2 - KIỂM TRA ĐỘ ỔN ĐỊNH PROCESSING TIME
#
# BỔ SUNG 7 LẦN ĐO, TỔNG CỘNG 10 LẦN
# =====================================================

import gc
import time
import numpy as np
import pandas as pd

# 1. Kiểm tra kết quả của Bước 15.1
CAC_PHUONG_PHAP_15_2 = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

assert len(ma_nguoi) == 3149006
assert len(ma_cong_thuc) == 3149006

assert callable(cham_diem)
assert callable(lay_top10_chung)

assert len(bang_do) == 9

assert set(
    bang_do["phuong_phap"]
) == set(CAC_PHUONG_PHAP_15_2)

for ten in CAC_PHUONG_PHAP_15_2:

    lan_cu = bang_do.loc[
        bang_do["phuong_phap"] == ten,
        "lan_do"
    ]

    assert set(lan_cu) == {1, 2, 3}

print("===== KIỂM TRA DỮ LIỆU =====")
print("Ứng viên:", len(ma_nguoi))
print("Lần đo đã có mỗi phương pháp: 3")
print("Lần đo bổ sung mỗi phương pháp: 7")

# 2. Bổ sung các lượt từ 4 đến 10
ket_qua_bo_sung = []

for lan in range(4, 11):

    print(f"\n===== LƯỢT ĐO {lan}/10 =====")

    # Luân phiên thứ tự để giảm ảnh hưởng
    # của việc phương pháp luôn chạy trước/sau
    dich = lan % len(CAC_PHUONG_PHAP_15_2)

    thu_tu = (
        CAC_PHUONG_PHAP_15_2[dich:]
        + CAC_PHUONG_PHAP_15_2[:dich]
    )

    for ten in thu_tu:

        gc.collect()

        # Đo thời gian chấm điểm
        t0 = time.perf_counter()

        diem = cham_diem(ten)

        t1 = time.perf_counter()

        # Đo thời gian xếp hạng
        top_idx = lay_top10_chung(diem)

        t2 = time.perf_counter()

        # Kiểm tra kết quả ngoài vùng đo
        top_chuan = top10_chuan[ten]

        np.testing.assert_array_equal(
            ma_nguoi[top_idx],
            top_chuan[
                "ma_nguoi_dung"
            ].to_numpy(dtype=np.int64)
        )

        np.testing.assert_array_equal(
            ma_cong_thuc[top_idx],
            top_chuan[
                "ma_cong_thuc"
            ].to_numpy(dtype=np.int64)
        )

        tg_cham = t1 - t0
        tg_xep = t2 - t1
        tg_tong = t2 - t0

        assert tg_cham > 0
        assert tg_xep > 0
        assert tg_tong > 0

        ket_qua_bo_sung.append({
            "phuong_phap": ten,
            "lan_do": lan,
            "cham_diem_giay": tg_cham,
            "xep_hang_giay": tg_xep,
            "tong_giay": tg_tong
        })

        print(
            f"{ten}: "
            f"chấm={tg_cham:.4f}s, "
            f"xếp={tg_xep:.4f}s, "
            f"tổng={tg_tong:.4f}s"
        )

        del diem, top_idx

# 3. Ghép với 3 lần đo đã có
bang_bo_sung = pd.DataFrame(
    ket_qua_bo_sung
)

bang_do_15_2 = pd.concat(
    [
        bang_do.copy(),
        bang_bo_sung
    ],
    ignore_index=True
)

assert len(bang_do_15_2) == 30

assert not bang_do_15_2.duplicated(
    ["phuong_phap", "lan_do"]
).any()

for ten in CAC_PHUONG_PHAP_15_2:

    ds_lan = bang_do_15_2.loc[
        bang_do_15_2["phuong_phap"] == ten,
        "lan_do"
    ]

    assert set(ds_lan) == set(
        range(1, 11)
    )

# 4. Thống kê độ ổn định
tong_hop_15_2 = []

for ten in CAC_PHUONG_PHAP_15_2:

    nhom = bang_do_15_2.loc[
        bang_do_15_2["phuong_phap"] == ten
    ].sort_values("lan_do")

    thoi_gian = nhom[
        "tong_giay"
    ].to_numpy(dtype=np.float64)

    trung_vi = float(
        np.median(thoi_gian)
    )

    q1, q3 = np.quantile(
        thoi_gian,
        [0.25, 0.75]
    )

    trung_binh = float(
        np.mean(thoi_gian)
    )

    do_lech_chuan = float(
        np.std(thoi_gian, ddof=1)
    )

    cv = (
        do_lech_chuan
        / trung_binh * 100
    )

    tong_hop_15_2.append({
        "phuong_phap": ten,
        "so_lan_do": len(thoi_gian),
        "cham_diem_trung_vi_giay": float(
            nhom["cham_diem_giay"].median()
        ),
        "xep_hang_trung_vi_giay": float(
            nhom["xep_hang_giay"].median()
        ),
        "tong_trung_vi_giay": trung_vi,
        "tong_nhanh_nhat_giay": float(
            np.min(thoi_gian)
        ),
        "tong_cham_nhat_giay": float(
            np.max(thoi_gian)
        ),
        "IQR_giay": float(q3 - q1),
        "CV_phan_tram": cv
    })

bang_tong_hop_15_2 = pd.DataFrame(
    tong_hop_15_2
)

# 5. Tính tỷ lệ thời gian so với Baseline
baseline_time = float(
    bang_tong_hop_15_2.loc[
        bang_tong_hop_15_2["phuong_phap"]
        == "Most Popular",
        "tong_trung_vi_giay"
    ].iloc[0]
)

bang_tong_hop_15_2[
    "ty_le_so_voi_baseline"
] = (
    bang_tong_hop_15_2[
        "tong_trung_vi_giay"
    ]
    / baseline_time
)

bang_tong_hop_15_2[
    "ung_vien_moi_giay"
] = (
    3149006
    / bang_tong_hop_15_2[
        "tong_trung_vi_giay"
    ]
)

# 6. In kết quả
print("\n===== KIỂM TOÁN BƯỚC 15.2 =====")

print(
    "Tổng số lượt đo:",
    len(bang_do_15_2)
)

print(
    "Số lần đo mỗi phương pháp:",
    10
)

print("\n===== THỜI GIAN 10 LẦN ĐO =====")

print(
    bang_do_15_2.sort_values(
        ["phuong_phap", "lan_do"]
    ).round(4).to_string(index=False)
)

print("\n===== THỐNG KÊ ĐỘ ỔN ĐỊNH =====")

print(
    bang_tong_hop_15_2.round(4)
    .to_string(index=False)
)

print("\n===== KẾT QUẢ BƯỚC 15.2 =====")

print("Cùng tập ứng viên Test: ĐẠT")
print("Cùng quy tắc Top-10: ĐẠT")
print("Toàn bộ Top-10: KHỚP")
print("Đủ 10 lần đo mỗi phương pháp: ĐẠT")
print("Đã tính trung vị, IQR và CV: ĐẠT")
print("KHÔNG HUẤN LUYỆN LẠI MÔ HÌNH")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 23
# =====================================================
# BƯỚC 15.3 - BENCHMARK SAU KHỞI ĐỘNG
#
# 5 LƯỢT KHỞI ĐỘNG + 10 LƯỢT ĐO CHÍNH THỨC
# =====================================================

import gc
import os
import sys
import time
import platform
import numpy as np
import pandas as pd
import lightgbm as lgb

PHUONG_PHAP = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

SO_KHOI_DONG = 5
SO_DO_CHINH = 10

# 1. Kiểm tra dữ liệu từ Bước 15.1
assert len(ma_nguoi) == 3149006
assert len(ma_cong_thuc) == 3149006
assert X_test.shape == (3149006, 5)
assert len(top10_chuan) == 3
assert vong == 95

assert callable(cham_diem)
assert callable(lay_top10_chung)

print("===== MÔI TRƯỜNG THỰC NGHIỆM =====")
print("Hệ điều hành:", platform.platform())
print("Python:", sys.version.split()[0])
print("LightGBM:", lgb.__version__)
print("CPU logic:", os.cpu_count())
print("LightGBM n_jobs:", model.get_params().get("n_jobs"))
print("Ứng viên:", len(ma_nguoi))
print("Khởi động/phương pháp:", SO_KHOI_DONG)
print("Đo chính/phương pháp:", SO_DO_CHINH)

# 2. Hàm thực hiện một lượt và kiểm tra Top-10
def mot_luot_do(ten):

    gc.collect()

    t0 = time.perf_counter()

    diem = cham_diem(ten)

    t1 = time.perf_counter()

    top_idx = lay_top10_chung(diem)

    t2 = time.perf_counter()

    # Kiểm tra sau khi đã kết thúc đo
    chuan = top10_chuan[ten]

    np.testing.assert_array_equal(
        ma_nguoi[top_idx],
        chuan["ma_nguoi_dung"].to_numpy(
            dtype=np.int64
        )
    )

    np.testing.assert_array_equal(
        ma_cong_thuc[top_idx],
        chuan["ma_cong_thuc"].to_numpy(
            dtype=np.int64
        )
    )

    kq = {
        "phuong_phap": ten,
        "cham_diem_giay": t1 - t0,
        "xep_hang_giay": t2 - t1,
        "tong_giay": t2 - t0
    }

    del diem, top_idx

    return kq

# 3. Khởi động - KHÔNG ghi nhận vào kết quả
print("\n===== GIAI ĐOẠN KHỞI ĐỘNG =====")

for lan in range(1, SO_KHOI_DONG + 1):

    dich = (lan - 1) % 3

    thu_tu = (
        PHUONG_PHAP[dich:]
        + PHUONG_PHAP[:dich]
    )

    for ten in thu_tu:
        mot_luot_do(ten)

    print(f"Đã khởi động {lan}/{SO_KHOI_DONG}")

# 4. Đo chính thức
print("\n===== GIAI ĐOẠN ĐO CHÍNH THỨC =====")

ket_qua_chinh = []

for lan in range(1, SO_DO_CHINH + 1):

    dich = (lan - 1) % 3

    thu_tu = (
        PHUONG_PHAP[dich:]
        + PHUONG_PHAP[:dich]
    )

    print(f"\nLượt {lan}/10")

    for ten in thu_tu:

        kq = mot_luot_do(ten)
        kq["lan_do"] = lan

        ket_qua_chinh.append(kq)

        print(
            f"{ten}: "
            f"chấm={kq['cham_diem_giay']:.4f}s, "
            f"xếp={kq['xep_hang_giay']:.4f}s, "
            f"tổng={kq['tong_giay']:.4f}s"
        )

bang_do_chinh = pd.DataFrame(
    ket_qua_chinh
)

assert len(bang_do_chinh) == 30

assert not bang_do_chinh.duplicated(
    ["phuong_phap", "lan_do"]
).any()

# 5. Thống kê độ ổn định
tong_hop = []

for ten in PHUONG_PHAP:

    nhom = (
        bang_do_chinh.loc[
            bang_do_chinh["phuong_phap"] == ten
        ]
        .sort_values("lan_do")
    )

    assert len(nhom) == 10

    tg = nhom["tong_giay"].to_numpy(
        dtype=np.float64
    )

    trung_vi = float(np.median(tg))

    q1, q3 = np.quantile(
        tg, [0.25, 0.75]
    )

    cv = float(
        np.std(tg, ddof=1)
        / np.mean(tg) * 100
    )

    # Kiểm tra xu hướng thời gian
    trung_vi_dau = float(
        np.median(tg[:5])
    )

    trung_vi_cuoi = float(
        np.median(tg[5:])
    )

    lech_nua_dau_cuoi = float(
        abs(trung_vi_dau - trung_vi_cuoi)
        / trung_vi_cuoi * 100
    )

    # Ngưỡng thực hành để nhận diện
    # độ dao động đáng chú ý;
    # không phải kiểm định thống kê.
    on_dinh = (
        cv <= 5.0
        and lech_nua_dau_cuoi <= 5.0
    )

    tong_hop.append({
        "phuong_phap": ten,
        "cham_diem_trung_vi": float(
            nhom["cham_diem_giay"].median()
        ),
        "xep_hang_trung_vi": float(
            nhom["xep_hang_giay"].median()
        ),
        "tong_trung_vi": trung_vi,
        "IQR_giay": float(q3 - q1),
        "CV_phan_tram": cv,
        "lech_nua_dau_cuoi_phan_tram":
            lech_nua_dau_cuoi,
        "on_dinh_theo_nguong": on_dinh
    })

bang_benchmark_cuoi = pd.DataFrame(
    tong_hop
)

baseline = float(
    bang_benchmark_cuoi.loc[
        bang_benchmark_cuoi["phuong_phap"]
        == "Most Popular",
        "tong_trung_vi"
    ].iloc[0]
)

bang_benchmark_cuoi[
    "ty_le_so_voi_baseline"
] = (
    bang_benchmark_cuoi["tong_trung_vi"]
    / baseline
)

bang_benchmark_cuoi[
    "ung_vien_moi_giay"
] = (
    3149006
    / bang_benchmark_cuoi["tong_trung_vi"]
)

# 6. Hiển thị
print("\n===== KẾT QUẢ BƯỚC 15.3 =====")

print("\nTHỜI GIAN 10 LƯỢT ĐO CHÍNH")
print(
    bang_do_chinh.sort_values(
        ["lan_do", "phuong_phap"]
    ).round(4).to_string(index=False)
)

print("\nTHỐNG KÊ BENCHMARK")
print(
    bang_benchmark_cuoi.round(4)
    .to_string(index=False)
)

print("\n===== ĐÁNH GIÁ ĐỘ ỔN ĐỊNH =====")

for dong in bang_benchmark_cuoi.itertuples(index=False):

    print(
        f"{dong.phuong_phap}: "
        f"CV={dong.CV_phan_tram:.2f}%, "
        f"lệch nửa đầu/cuối="
        f"{dong.lech_nua_dau_cuoi_phan_tram:.2f}%, "
        f"đạt ngưỡng="
        f"{dong.on_dinh_theo_nguong}"
    )

print("\n===== KIỂM TRA =====")
print("Đã khởi động 5 lượt/phương pháp: ĐẠT")
print("Đủ 10 lượt đo chính/phương pháp: ĐẠT")
print("Cùng tập ứng viên Test: ĐẠT")
print("Top-10 khớp file đã lưu: ĐẠT")
print("Không tính thời gian tải dữ liệu: ĐẠT")
print("Không huấn luyện lại mô hình: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 24
from pathlib import Path
import pandas as pd

DATA = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cac_giai_doan = {
    "Dữ liệu đã làm sạch": [
        "cong_thuc_sach.csv",
        "tuong_tac_sach.csv"
    ],
    "Chia dữ liệu theo thời gian": [
        "train.csv",
        "validation.csv",
        "test.csv"
    ],
    "Ground Truth và ứng viên": [
        "ground_truth_test.csv",
        "ung_vien_test.csv"
    ],
    "Ba phương pháp gợi ý": [
        "top10_most_popular_test.csv",
        "top10_rule_based_test.csv",
        "top10_lightgbm_test.csv"
    ],
    "Đánh giá kết quả": [
        "ket_qua_danh_gia_test.csv"
    ]
}

ket_qua = []

for giai_doan, danh_sach in cac_giai_doan.items():
    for ten_file in danh_sach:
        duong_dan = DATA / ten_file
        ket_qua.append({
            "Giai_doan": giai_doan,
            "Ten_file": ten_file,
            "Trang_thai": (
                "Có" if duong_dan.is_file()
                else "Chưa tìm thấy"
            )
        })

bang_kiem_tra = pd.DataFrame(ket_qua)

print("===== KIỂM TRA QUY TRÌNH NGHIÊN CỨU =====")
print(bang_kiem_tra.to_string(index=False))

print("\nSố tệp tìm thấy:",
      (bang_kiem_tra["Trang_thai"] == "Có").sum(),
      "/", len(bang_kiem_tra))


#### CELL 26
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
import platform
import sys
import os
import pandas as pd

DATA = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

print("===== 1. MÔI TRƯỜNG THỰC NGHIỆM =====")
print("Hệ điều hành:", platform.platform())
print("Bộ xử lý:", platform.processor() or "Chưa xác định")
print("Số luồng CPU:", os.cpu_count())
print("Python:", sys.version.split()[0])

print("\n===== 2. PHIÊN BẢN THƯ VIỆN =====")

for ten in [
    "numpy",
    "pandas",
    "scikit-learn",
    "lightgbm",
    "scipy",
    "matplotlib",
    "joblib"
]:
    try:
        print(f"{ten}: {version(ten)}")
    except PackageNotFoundError:
        print(f"{ten}: Chưa cài đặt")

print("\n===== 3. TRỌNG SỐ RULE-BASED =====")

file_rule = DATA / "trong_so_rule_based_tot_nhat.csv"

if file_rule.exists():
    print(pd.read_csv(file_rule).to_string(index=False))
else:
    print("Chưa tìm thấy file trọng số")

print("\n===== 4. CẤU HÌNH LIGHTGBM =====")

file_lgbm = DATA / "cau_hinh_lightgbm_tot_nhat.csv"

if file_lgbm.exists():
    print(pd.read_csv(file_lgbm).to_string(index=False))
else:
    print("Chưa tìm thấy file cấu hình")

print("\n===== HOÀN THÀNH KIỂM TRA 4.1 =====")


#### CELL 28
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# BƯỚC 4.2 – SO SÁNH CHẤT LƯỢNG TOP-10
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc kết quả đánh giá Test đã tính
duong_dan = thu_muc / "ket_qua_danh_gia_test.csv"
df = pd.read_csv(duong_dan)

cac_phuong_phap = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

cac_chi_so = [
    "precision10",
    "recall10",
    "ndcg10"
]

# 2. Kiểm tra tính đầy đủ
cot_can_co = ["phuong_phap", "so_nguoi_dung"] + cac_chi_so

assert set(cot_can_co).issubset(df.columns)
assert set(df["phuong_phap"]) == set(cac_phuong_phap)
assert (df["so_nguoi_dung"] == 3138).all()
assert df[cac_chi_so].notna().all().all()
assert df[cac_chi_so].apply(
    lambda col: col.between(0, 1).all()
).all()

# 3. Sắp xếp các phương pháp
df = df.set_index("phuong_phap").loc[cac_phuong_phap]

# 4. Xuất bảng kết quả
bang = df[cac_chi_so].rename(columns={
    "precision10": "Precision@10",
    "recall10": "Recall@10",
    "ndcg10": "NDCG@10"
})

print("===== BẢNG 4.3 – KẾT QUẢ TEST =====")
print(bang.to_string(float_format=lambda x: f"{x:.6f}"))

# 5. Tính cải thiện tương đối của LightGBM
print("\n===== LIGHTGBM SO VỚI MOST POPULAR =====")

for chi_so in cac_chi_so:
    lgbm = df.loc["LightGBM Ranker", chi_so]
    popular = df.loc["Most Popular", chi_so]

    muc_tang = (lgbm - popular) / popular * 100

    print(f"{chi_so}: +{muc_tang:.2f}%")

# 6. Tạo biểu đồ cột nhóm
x = np.arange(len(cac_chi_so))
width = 0.24

fig, ax = plt.subplots(figsize=(9, 5))

for i, phuong_phap in enumerate(cac_phuong_phap):
    gia_tri = df.loc[phuong_phap, cac_chi_so].to_numpy(
        dtype=float
    )

    cot = ax.bar(
        x + (i - 1) * width,
        gia_tri,
        width,
        label=phuong_phap
    )

    ax.bar_label(cot, fmt="%.3f", padding=3, fontsize=8)

ax.set_xticks(x)
ax.set_xticklabels([
    "Precision@10",
    "Recall@10",
    "NDCG@10"
])

ax.set_ylabel("Metric value")
ax.set_ylim(0, 0.45)
ax.legend()
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()

# 7. Lưu hình chất lượng cao để chèn Word
duong_dan_hinh = (
    thu_muc / "hinh_4_1_so_sanh_top10.png"
)

fig.savefig(
    duong_dan_hinh,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nĐã lưu biểu đồ tại:")
print(duong_dan_hinh)
print("===== HOÀN THÀNH BƯỚC 4.2 =====")


#### CELL 30
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc kết quả Coverage@10 đã tính
duong_dan = thu_muc / "ket_qua_coverage_test.csv"
df = pd.read_csv(duong_dan)

cac_phuong_phap = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

cot_can_co = [
    "phuong_phap",
    "so_cong_thuc_duoc_goi_y",
    "so_cong_thuc_du_dieu_kien",
    "coverage10"
]

assert set(cot_can_co).issubset(df.columns)
assert len(df) == 3
assert df["phuong_phap"].is_unique
assert set(df["phuong_phap"]) == set(cac_phuong_phap)

df = df.set_index("phuong_phap").loc[cac_phuong_phap]

# 2. Kiểm tra phép tính
assert df["so_cong_thuc_du_dieu_kien"].nunique() == 1
assert (
    df["so_cong_thuc_duoc_goi_y"]
    <= df["so_cong_thuc_du_dieu_kien"]
).all()

assert np.allclose(
    df["coverage10"],
    df["so_cong_thuc_duoc_goi_y"]
    / df["so_cong_thuc_du_dieu_kien"]
)

# 3. Hiển thị bảng
bang = df[[
    "so_cong_thuc_duoc_goi_y",
    "so_cong_thuc_du_dieu_kien",
    "coverage10"
]].copy()

bang["Coverage (%)"] = bang["coverage10"] * 100

print("===== BẢNG 4.4 – COVERAGE@10 =====")
print(bang.to_string(float_format=lambda x: f"{x:.4f}"))

# 4. Vẽ biểu đồ
ten_hien_thi = [
    "Most Popular",
    "Rule-Based Scoring",
    "LightGBM Ranker"
]

gia_tri = df["coverage10"].to_numpy() * 100

fig, ax = plt.subplots(figsize=(9, 5))

cot = ax.bar(ten_hien_thi, gia_tri, width=0.55)

ax.bar_label(
    cot,
    labels=[f"{x:.2f}%" for x in gia_tri],
    padding=4
)

ax.set_ylabel("Coverage@10 (%)")
ax.set_xlabel("Phương pháp gợi ý")
ax.set_ylim(0, max(gia_tri) * 1.2)
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()

# 5. Lưu biểu đồ vào thư mục dữ liệu
duong_dan_hinh = (
    thu_muc / "hinh_4_2_coverage_test.png"
)

fig.savefig(
    duong_dan_hinh,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nĐã lưu biểu đồ:", duong_dan_hinh)
print("===== HOÀN THÀNH BƯỚC 4.3 =====")


#### CELL 32
import pandas as pd
from pathlib import Path

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# Các tệp cần thiết cho phép đo thời gian
cac_file = {
    "Tập đặc trưng Test": "dac_trung_test_lightgbm.csv",
    "Điểm phổ biến": "do_pho_bien_test.csv",
    "Trọng số Rule-Based": "trong_so_rule_based_tot_nhat.csv",
    "Mô hình LightGBM": "mo_hinh_lightgbm_ranker_100_vong.joblib",
    "Cấu hình LightGBM": "cau_hinh_lightgbm_tot_nhat.csv",
    "Top-10 Most Popular": "top10_most_popular_test.csv",
    "Top-10 Rule-Based": "top10_rule_based_test.csv",
    "Top-10 LightGBM": "top10_lightgbm_test.csv"
}

print("===== KIỂM TRA ĐẦU VÀO BENCHMARK =====")

for mo_ta, ten_file in cac_file.items():
    duong_dan = thu_muc / ten_file

    if duong_dan.is_file():
        print(f"[OK] {mo_ta}: {ten_file}")
    else:
        print(f"[THIẾU] {mo_ta}: {ten_file}")

print("\n===== CÁC CỘT ĐẶC TRƯNG TEST =====")

duong_dan = thu_muc / "dac_trung_test_lightgbm.csv"

if duong_dan.is_file():
    mau = pd.read_csv(duong_dan, nrows=5)
    print(mau.dtypes.to_string())
    print("\nDữ liệu mẫu:")
    print(mau.head().to_string(index=False))

print("\n===== HOÀN THÀNH KIỂM TRA =====")


#### CELL 33
import pandas as pd
import numpy as np
import joblib
import time
import gc
import random
from pathlib import Path

# ==========================================
# BƯỚC 4.4.2 – BENCHMARK TOP-10 TRÊN TEST
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cot_dac_trung = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

cot_dinh_danh = [
    "ma_nguoi_dung",
    "ma_cong_thuc"
]

# 1. Nạp dữ liệu trước khi đo
print("Đang nạp dữ liệu Test...")

test = pd.read_csv(
    thu_muc / "dac_trung_test_lightgbm.csv",
    usecols=cot_dinh_danh + cot_dac_trung,
    dtype={
        "ma_nguoi_dung": "int64",
        "ma_cong_thuc": "int64",
        **{cot: "float32" for cot in cot_dac_trung}
    }
)

assert len(test) == 3_149_006
assert test["ma_nguoi_dung"].nunique() == 3_138

# 2. Điểm Most Popular
do_pho_bien = pd.read_csv(
    thu_muc / "do_pho_bien_test.csv"
)

bang_pho_bien = do_pho_bien.set_index(
    "ma_cong_thuc"
)["diem_pho_bien"]

# 3. Trọng số Rule-Based
trong_so = pd.read_csv(
    thu_muc / "trong_so_rule_based_tot_nhat.csv"
).iloc[0]

w1 = float(trong_so["w_nguyen_lieu"])
w2 = float(trong_so["w_thoi_gian"])
w3 = float(trong_so["w_dinh_duong"])

assert np.isclose(w1 + w2 + w3, 1.0)

# 4. Mô hình LightGBM
mo_hinh = joblib.load(
    thu_muc / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

cau_hinh = pd.read_csv(
    thu_muc / "cau_hinh_lightgbm_tot_nhat.csv"
)

so_vong = int(cau_hinh.loc[0, "vong_tot_nhat"])

assert so_vong == 95

# 5. Hàm tính điểm và tạo Top-10
def tao_top10_benchmark(phuong_phap):

    if phuong_phap == "Most Popular":
        diem = (
            test["ma_cong_thuc"]
            .map(bang_pho_bien)
            .fillna(0)
            .to_numpy()
        )

    elif phuong_phap == "Rule-Based":
        diem = (
            w1 * test["diem_nguyen_lieu"]
            + w2 * test["diem_thoi_gian"]
            + w3 * test["diem_dinh_duong"]
        ).to_numpy()

    elif phuong_phap == "LightGBM Ranker":
        diem = mo_hinh.predict(
            test[cot_dac_trung],
            num_iteration=so_vong
        )

    else:
        raise ValueError("Phương pháp không hợp lệ")

    # Sắp xếp cùng quy tắc cho cả ba phương pháp
    bang = test[cot_dinh_danh].copy()
    bang["diem"] = diem

    bang.sort_values(
        ["ma_nguoi_dung", "diem", "ma_cong_thuc"],
        ascending=[True, False, True],
        kind="stable",
        inplace=True
    )

    top10 = (
        bang.groupby("ma_nguoi_dung", sort=False)
        .head(10)[cot_dinh_danh]
        .copy()
    )

    top10["thu_hang"] = (
        top10.groupby("ma_nguoi_dung", sort=False)
        .cumcount() + 1
    )

    return top10

cac_phuong_phap = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

cac_file_top10 = {
    "Most Popular": "top10_most_popular_test.csv",
    "Rule-Based": "top10_rule_based_test.csv",
    "LightGBM Ranker": "top10_lightgbm_test.csv"
}

# 6. Kiểm tra Top-10 tạo lại trước khi benchmark
print("\n===== KIỂM TRA TÍNH NHẤT QUÁN =====")

cot_so_sanh = [
    "ma_nguoi_dung",
    "thu_hang",
    "ma_cong_thuc"
]

for phuong_phap in cac_phuong_phap:

    ket_qua_moi = tao_top10_benchmark(phuong_phap)

    ket_qua_cu = pd.read_csv(
        thu_muc / cac_file_top10[phuong_phap],
        usecols=cot_so_sanh
    )

    ket_qua_moi = (
        ket_qua_moi[cot_so_sanh]
        .sort_values(["ma_nguoi_dung", "thu_hang"])
        .reset_index(drop=True)
    )

    ket_qua_cu = (
        ket_qua_cu[cot_so_sanh]
        .sort_values(["ma_nguoi_dung", "thu_hang"])
        .reset_index(drop=True)
    )

    khop = np.array_equal(
        ket_qua_moi.to_numpy(),
        ket_qua_cu.to_numpy()
    )

    print(
        f"{phuong_phap}:",
        "KHỚP" if khop else "KHÔNG KHỚP"
    )

    if not khop:
        raise AssertionError(
            f"Top-10 của {phuong_phap} chưa khớp. "
            "Dừng benchmark để kiểm tra."
        )

    del ket_qua_moi, ket_qua_cu
    gc.collect()

# 7. Đo lặp lại ba lần
print("\n===== ĐO THỜI GIAN XỬ LÝ =====")

ket_qua_thoi_gian = []

bo_tron = random.Random(42)

for lan in range(1, 4):

    # Đổi thứ tự chạy để giảm ảnh hưởng của vị trí đo
    thu_tu = cac_phuong_phap.copy()
    bo_tron.shuffle(thu_tu)

    print(f"\nLần đo {lan}")

    for phuong_phap in thu_tu:

        gc.collect()

        bat_dau = time.perf_counter()

        top10 = tao_top10_benchmark(phuong_phap)

        thoi_gian = (
            time.perf_counter() - bat_dau
        )

        assert len(top10) == 31_380

        ket_qua_thoi_gian.append({
            "phuong_phap": phuong_phap,
            "lan_do": lan,
            "thoi_gian_giay": thoi_gian
        })

        print(
            f"{phuong_phap}: {thoi_gian:.4f} giây"
        )

        del top10

# 8. Tổng hợp kết quả
df_thoi_gian = pd.DataFrame(ket_qua_thoi_gian)

bang_tong_hop = (
    df_thoi_gian
    .groupby("phuong_phap")["thoi_gian_giay"]
    .agg(
        trung_binh="mean",
        trung_vi="median",
        nho_nhat="min",
        lon_nhat="max"
    )
    .loc[cac_phuong_phap]
)

print("\n===== KẾT QUẢ BENCHMARK =====")
print(
    bang_tong_hop.to_string(
        float_format=lambda x: f"{x:.4f}"
    )
)

print("\nHoàn thành phép đo, chưa ghi đè file nào.")


#### CELL 34
import matplotlib.pyplot as plt
from pathlib import Path

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# Sử dụng kết quả benchmark đã tính
cac_phuong_phap = [
    "Most Popular",
    "Rule-Based",
    "LightGBM Ranker"
]

thoi_gian = bang_tong_hop.loc[
    cac_phuong_phap, "trung_vi"
]

ten_hien_thi = [
    "Most Popular",
    "Rule-Based Scoring",
    "LightGBM Ranker"
]

# Tạo biểu đồ
fig, ax = plt.subplots(figsize=(9, 5))

cot = ax.bar(
    ten_hien_thi,
    thoi_gian.values,
    width=0.55
)

ax.bar_label(
    cot,
    labels=[
        f"{gia_tri:.4f}"
        for gia_tri in thoi_gian.values
    ],
    padding=4
)

ax.set_ylabel("Thời gian xử lý (giây)")
ax.set_xlabel("Phương pháp gợi ý")
ax.set_title(
    "So sánh thời gian xử lý Top-10 trên tập Test"
)
ax.set_ylim(0, thoi_gian.max() * 1.2)
ax.grid(axis="y", alpha=0.2)

fig.tight_layout()

# Lưu ảnh chất lượng cao
duong_dan_hinh = (
    thu_muc / "hinh_4_3_thoi_gian_xu_ly.png"
)

fig.savefig(
    duong_dan_hinh,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# Lưu kết quả để có thể kiểm chứng về sau
df_thoi_gian.to_csv(
    thu_muc / "benchmark_top10_chuong4.csv",
    index=False,
    encoding="utf-8-sig"
)

print("Đã lưu biểu đồ:", duong_dan_hinh)
print("Đã lưu dữ liệu benchmark.")


#### CELL 36
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 4.5.1 – KIỂM TRA PAIRED BOOTSTRAP
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc kết quả đã lưu
bootstrap = pd.read_csv(
    thu_muc / "kiem_dinh_bootstrap_test.csv"
)

tung_nguoi = pd.read_csv(
    thu_muc / "ket_qua_danh_gia_tung_nguoi_test.csv"
)

# 2. Kiểm tra số người dùng và kết quả
assert tung_nguoi["ma_nguoi_dung"].nunique() == 3138
assert len(tung_nguoi) == 3138 * 3

assert not tung_nguoi.duplicated(
    ["ma_nguoi_dung", "phuong_phap"]
).any()

assert len(bootstrap) == 9

cac_cot = [
    "chi_so",
    "phuong_phap_a",
    "phuong_phap_b",
    "chenh_lech_trung_binh",
    "ci95_duoi",
    "ci95_tren",
    "ci95_chua_0"
]

assert set(cac_cot).issubset(bootstrap.columns)

# 3. Kiểm tra chênh lệch từ dữ liệu từng người
for row in bootstrap.itertuples(index=False):
    bang = tung_nguoi.pivot(
        index="ma_nguoi_dung",
        columns="phuong_phap",
        values=row.chi_so
    )

    chenh_lech = (
        bang[row.phuong_phap_a]
        - bang[row.phuong_phap_b]
    ).mean()

    assert np.isclose(
        chenh_lech,
        row.chenh_lech_trung_binh,
        atol=1e-6
    )

# 4. Kiểm tra khoảng tin cậy
assert (
    bootstrap["ci95_duoi"]
    <= bootstrap["ci95_tren"]
).all()

kiem_tra_chua_0 = (
    (bootstrap["ci95_duoi"] <= 0)
    & (bootstrap["ci95_tren"] >= 0)
)

assert (
    kiem_tra_chua_0.to_numpy()
    == bootstrap["ci95_chua_0"].to_numpy()
).all()

# 5. Hiển thị bảng
bang = bootstrap[cac_cot].copy()

bang["cap_so_sanh"] = (
    bang["phuong_phap_a"]
    + " - "
    + bang["phuong_phap_b"]
)

bang["CI 95%"] = [
    f"[{a:.6f}; {b:.6f}]"
    for a, b in zip(
        bang["ci95_duoi"],
        bang["ci95_tren"]
    )
]

bang["Chứa 0?"] = bang["ci95_chua_0"].map({
    True: "Có",
    False: "Không"
})

print("===== BẢNG 4.6 – PAIRED BOOTSTRAP =====")

print(
    bang[[
        "chi_so",
        "cap_so_sanh",
        "chenh_lech_trung_binh",
        "CI 95%",
        "Chứa 0?"
    ]].to_string(
        index=False,
        float_format=lambda x: f"{x:.6f}"
    )
)

print("\nSố người dùng: 3138")
print("Số lần bootstrap theo notebook: 5000")
print("Kiểm tra: ĐẠT")


#### CELL 37
%matplotlib inline
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib import font_manager

# ====== 1) SỐ LIỆU (lấy từ Bảng 4.3, 4.4, 4.5) ======
methods = ["Most Popular", "Rule-Based", "LightGBM"]
quality = {                       # Precision@10, Recall@10, NDCG@10
    "Most Popular": [0.085946, 0.361182, 0.280836],
    "Rule-Based":   [0.013512, 0.046078, 0.031336],
    "LightGBM":     [0.088815, 0.372462, 0.288915],
}
coverage = [1.3874, 5.6902, 1.5664]   # Coverage@10 (%)
time_med = [1.1758, 1.5748, 3.1514]   # thời gian trung vị (giây)

# ====== 2) CẤU HÌNH ======
fonts = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = "Times New Roman" if "Times New Roman" in fonts else "DejaVu Serif"
plt.rcParams["font.size"] = 8

cols = ["#2a78d6", "#eb6834", "#1baf7a"]   # MP, RB, LGBM
hat  = ["", "//", "xx"]                     # nét gạch để phân biệt khi in đen trắng
ink, mut = "#0b0b0b", "#52514e"
fmt = lambda v, d: f"{v:.{d}f}".replace(".", ",")

fig, ax = plt.subplots(1, 3, figsize=(6.5, 2.2), dpi=300,
                       gridspec_kw={"width_ratios": [1.55, 1, 1], "wspace": 0.42})

# (a) Chất lượng Top-10
a, w = ax[0], 0.26
for j, name in enumerate(methods):
    xs = [i + (j - 1) * w for i in range(3)]
    a.bar(xs, quality[name], w * 0.88, color=cols[j], hatch=hat[j], edgecolor="white", linewidth=0.6)
    for x, v in zip(xs, quality[name]):
        a.text(x, v + 0.008, fmt(v, 3), ha="center", va="bottom", fontsize=6.2, color=ink, rotation=90)
a.set_xticks(range(3)); a.set_xticklabels(["Precision@10", "Recall@10", "NDCG@10"])
a.set_ylim(0, 0.5); a.set_ylabel("Giá trị trung bình")
a.set_title("(a) Chất lượng Top-10", fontsize=8, color=ink, loc="left")

# (b) Coverage@10
b = ax[1]
b.bar(range(3), coverage, 0.62, color=cols, edgecolor="white")
for i, h in enumerate(hat): b.patches[i].set_hatch(h)
for i, v in enumerate(coverage): b.text(i, v + 0.12, fmt(v, 2), ha="center", fontsize=6.5, color=ink)
b.set_xticks(range(3)); b.set_xticklabels(["MP", "RB", "LGBM"])
b.set_ylim(0, 6.8); b.set_ylabel("Coverage@10 (%)")
b.set_title("(b) Độ bao phủ", fontsize=8, color=ink, loc="left")

# (c) Thời gian xử lý
c = ax[2]
c.bar(range(3), time_med, 0.62, color=cols, edgecolor="white")
for i, h in enumerate(hat): c.patches[i].set_hatch(h)
for i, v in enumerate(time_med): c.text(i, v + 0.06, fmt(v, 2), ha="center", fontsize=6.5, color=ink)
c.set_xticks(range(3)); c.set_xticklabels(["MP", "RB", "LGBM"])
c.set_ylim(0, 3.7); c.set_ylabel("Thời gian trung vị (giây)")
c.set_title("(c) Thời gian xử lý", fontsize=8, color=ink, loc="left")

for x in ax:
    for s in ("top", "right"): x.spines[s].set_visible(False)
    for s in ("left", "bottom"): x.spines[s].set_color("#9a9992")
    x.tick_params(colors=mut, length=2, labelsize=6.8)
    x.yaxis.label.set_color(mut); x.yaxis.label.set_fontsize(7)
    x.grid(axis="y", color="#e3e2dd", linewidth=0.5); x.set_axisbelow(True)

labels = ["Most Popular (MP)", "Rule-Based Scoring (RB)", "LightGBM Ranker (LGBM)"]
fig.legend(handles=[Patch(facecolor=cols[i], hatch=hat[i], edgecolor="white", label=labels[i]) for i in range(3)],
           loc="lower center", ncol=3, frameon=False, fontsize=7.2,
           bbox_to_anchor=(0.5, 0.0), handlelength=1.6)
fig.subplots_adjust(left=0.07, right=0.99, top=0.9, bottom=0.25)

fig.savefig("fig1.png", dpi=300, facecolor="white", bbox_inches="tight")
plt.show()

#### CELL 38
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

print("Thư mục gốc tồn tại:", ROOT.exists())

print("\n===== DANH SÁCH FILE CSV =====")

for file in sorted(ROOT.rglob("*.csv")):
    print(file.relative_to(ROOT))

#### CELL 39
# ===== BƯỚC 2a: ĐỌC DỮ LIỆU =====

import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

# Thư mục dữ liệu đã xử lý
PROC = ROOT / "data" / "foodcom_processed"

# Thư mục dữ liệu tiếng Việt
VIET = ROOT / "data" / "foodcom_vietnamese"

# Đọc dữ liệu đánh giá
danh_gia = pd.read_csv(
    VIET / "danh_gia_tieng_viet.csv",
    usecols=["diem_danh_gia"]
)

print("===== KIỂM TRA DỮ LIỆU =====")
print("Thư mục gốc tồn tại:", ROOT.exists())
print("Tệp đánh giá tồn tại:", (VIET / "danh_gia_tieng_viet.csv").exists())
print("Số lượt đánh giá:", len(danh_gia))
print("Các cột:", danh_gia.columns.tolist())

#### CELL 40
# ==================================================
# HÌNH 2 – PHÂN BỐ ĐIỂM ĐÁNH GIÁ VÀ TƯƠNG TÁC THEO NĂM
# (a) lấy từ danh_gia_tieng_viet.csv (toàn bộ 1.401.982 đánh giá)
# (b) lấy từ tuong_tac_sach.csv (dữ liệu sạch, có vạch chia Train/Val/Test)
# CHỈ ĐỌC DỮ LIỆU – KHÔNG GHI ĐÈ FILE NGUỒN
# ==================================================
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")
PROC = ROOT / "data" / "foodcom_processed"
VIET = ROOT / "data" / "foodcom_vietnamese"

# ---------- 1. Dữ liệu ----------
# (a) phân bố điểm
danh_gia = pd.read_csv(VIET / "danh_gia_tieng_viet.csv", usecols=["diem_danh_gia"])
phan_bo_diem = danh_gia["diem_danh_gia"].value_counts().sort_index()      # 0..5

# (b) tương tác theo năm + mốc chia thời gian (đúng như Bước 6.1)
tt = pd.read_csv(PROC / "tuong_tac_sach.csv", low_memory=False)
tt["ngay_danh_gia"] = pd.to_datetime(tt["ngay_danh_gia"], errors="coerce", utc=True)
tt = tt.sort_values(["ngay_danh_gia", "ma_danh_gia"]).reset_index(drop=True)

tong = len(tt)
moc_train      = tt.loc[int(tong * 0.70), "ngay_danh_gia"]
moc_validation = tt.loc[int(tong * 0.85), "ngay_danh_gia"]

theo_nam = tt["ngay_danh_gia"].dt.year.value_counts().sort_index()
nam, so_tt = theo_nam.index.tolist(), theo_nam.values

# đổi mốc ngày -> vị trí trên trục năm (ví dụ 2010-06-24 -> 2010,48)
def nam_thap_phan(ts):
    dau  = pd.Timestamp(year=ts.year, month=1, day=1, tz="UTC")
    cuoi = pd.Timestamp(year=ts.year + 1, month=1, day=1, tz="UTC")
    return ts.year + (ts - dau) / (cuoi - dau)

x_train = float(nam_thap_phan(moc_train))
x_val   = float(nam_thap_phan(moc_validation))

# ---------- 2. Vẽ ----------
plt.rcParams["font.family"] = "Times New Roman"
BL, INK, MUT = "#2a78d6", "#0b0b0b", "#52514e"
cham = lambda v: f"{int(v):,}".replace(",", ".")      # 1012082 -> 1.012.082

fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.0), dpi=300,
                       gridspec_kw={"width_ratios": [1, 1.45], "wspace": 0.32})

# (a) cột phân bố điểm
a = ax[0]
a.bar(phan_bo_diem.index, phan_bo_diem.values / 1e6, 0.62, color=BL, edgecolor="white")
for s, v in phan_bo_diem.items():
    a.text(s, v / 1e6 + 0.025, cham(v), ha="center", va="bottom",
           fontsize=5.8, color=INK, rotation=90)
a.set_xticks(range(6)); a.set_xlabel("Số sao"); a.set_ylim(0, 1.28)
a.set_yticks([0, .25, .5, .75, 1.0])
a.set_yticklabels(["0", "0,25", "0,5", "0,75", "1,0"])
a.set_ylabel("Số đánh giá (triệu)")
a.set_title("(a) Phân bố điểm đánh giá", fontsize=8, loc="left", color=INK)

# (b) đường tương tác theo năm
b = ax[1]
b.plot(nam, so_tt / 1e3, color=BL, lw=1.6, marker="o", ms=3, mfc=BL, mec="white", mew=0.6)
for xv in (x_train, x_val):
    b.axvline(xv, color="#9a9992", lw=0.8, ls=(0, (3, 2)))
b.text(x_train - 0.25, 32, "Train |\nValidation", ha="right", va="center", fontsize=6, color=MUT)
b.text(x_val + 0.25, 150, "Validation |\nTest", ha="left", va="center", fontsize=6, color=MUT)

dinh = theo_nam.idxmax()                       # năm cao nhất (2008)
b.annotate(f"{dinh}: {cham(theo_nam.max())}", (dinh, theo_nam.max() / 1e3),
           xytext=(dinh - 4.8, 171), fontsize=6.2, color=INK, va="center",
           arrowprops=dict(arrowstyle="-", lw=0.6, color=MUT))
b.set_xticks([2000, 2004, 2008, 2012, 2016, 2020]); b.set_ylim(0, 190)
b.set_ylabel("Số tương tác (nghìn)")
b.set_title("(b) Tương tác theo năm", fontsize=8, loc="left", color=INK)

# định dạng chung
for x in ax:
    for s in ("top", "right"): x.spines[s].set_visible(False)
    for s in ("left", "bottom"): x.spines[s].set_color("#9a9992")
    x.tick_params(colors=MUT, length=2, labelsize=6.8)
    x.xaxis.label.set_color(MUT); x.xaxis.label.set_fontsize(7)
    x.yaxis.label.set_color(MUT); x.yaxis.label.set_fontsize(7)
    x.grid(axis="y", color="#e3e2dd", lw=0.5); x.set_axisbelow(True)

fig.subplots_adjust(left=0.075, right=0.99, top=0.9, bottom=0.17)
fig.savefig(ROOT / "hinh2_eda.png", dpi=300, facecolor="white")
plt.show()

#### CELL 41
# ==================================================
# HÌNH 3 – LỰA CHỌN THAM SỐ TRÊN VALIDATION (tách thành 2 biểu đồ)
# Hình 3a: 10 tổ hợp trọng số Rule-Based tốt nhất
# Hình 3b: NDCG@10 của LightGBM theo số vòng boosting
# CHỈ ĐỌC DỮ LIỆU – KHÔNG GHI ĐÈ FILE NGUỒN
# ==================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ---------- ĐƯỜNG DẪN ----------
ROOT = Path(r"D:\Downloads\MealKit_DuLieu")
THU_MUC = ROOT / "data" / "foodcom_processed"

plt.rcParams["font.family"] = "Times New Roman"

BL, INK, MUT = "#2a78d6", "#0b0b0b", "#52514e"
phay = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")

def dinh_dang(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#9a9992")
    ax.tick_params(colors=MUT, length=2, labelsize=6.8)
    ax.xaxis.label.set_color(MUT)
    ax.xaxis.label.set_fontsize(7)
    ax.yaxis.label.set_color(MUT)
    ax.yaxis.label.set_fontsize(7)
    ax.set_axisbelow(True)

# ---------- 1. DỮ LIỆU ----------
rb = pd.read_csv(THU_MUC / "toi_uu_trong_so_rule_based.csv")

top10 = rb.sort_values(
    "ndcg_10_validation",
    ascending=False,
    kind="stable"
).head(10)

lg = pd.read_csv(
    THU_MUC / "lua_chon_vong_lightgbm.csv"
).sort_values("so_vong")

dong_tot = lg.loc[lg["ndcg10_validation"].idxmax()]

vong_tot = int(dong_tot["so_vong"])
ndcg_tot = float(dong_tot["ndcg10_validation"])

# ==================================================
# HÌNH 3a – 10 TỔ HỢP TRỌNG SỐ TỐT NHẤT
# ==================================================

fig_a, a = plt.subplots(figsize=(3.4, 2.3), dpi=300)

for i, (_, r) in enumerate(top10.iterrows()):
    v = r["ndcg_10_validation"]

    a.barh(
        i, v * 1000, 0.62,
        color=BL,
        edgecolor="white"
    )

    a.text(
        v * 1000 + 0.25,
        i,
        phay(v, 6),
        va="center",
        fontsize=6,
        color=INK
    )

a.set_yticks(range(10))

a.set_yticklabels(
    [
        f"{phay(r.w_nguyen_lieu)} / "
        f"{phay(r.w_thoi_gian)} / "
        f"{phay(r.w_dinh_duong)}"
        for r in top10.itertuples()
    ],
    fontsize=6.4
)

a.invert_yaxis()

a.set_xlim(0, 34)
a.set_xticks([0, 10, 20, 30])
a.set_xticklabels(["0", "0,01", "0,02", "0,03"])

a.set_xlabel("NDCG@10 trên Validation")

a.set_ylabel(
    "Trọng số\n(nguyên liệu / thời gian / dinh dưỡng)",
    fontsize=6.2
)

a.set_title(
    "(a) 10 tổ hợp trọng số tốt nhất",
    fontsize=8,
    loc="left",
    color=INK
)

dinh_dang(a)
a.grid(axis="x", color="#e3e2dd", lw=0.5)

fig_a.subplots_adjust(
    left=0.30,
    right=0.98,
    top=0.9,
    bottom=0.2
)

fig_a.savefig(
    THU_MUC / "hinh3a_trong_so_rule_based.png",
    dpi=300,
    facecolor="white"
)

plt.show()

# ==================================================
# HÌNH 3b – NDCG@10 THEO SỐ VÒNG BOOSTING
# ==================================================

fig_b, b = plt.subplots(figsize=(3.4, 2.3), dpi=300)

b.plot(
    lg["so_vong"],
    lg["ndcg10_validation"],
    color=BL,
    lw=1.6,
    marker="o",
    ms=3,
    mfc=BL,
    mec="white",
    mew=0.6
)

b.plot(
    [vong_tot],
    [ndcg_tot],
    marker="o",
    ms=5.5,
    mfc=BL,
    mec=INK,
    mew=1.0,
    ls="none"
)

b.annotate(
    f"Vòng {vong_tot}: {phay(ndcg_tot, 6)}",
    (vong_tot, ndcg_tot),
    xytext=(58, 0.2555),
    fontsize=6.4,
    color=INK,
    va="center",
    arrowprops=dict(
        arrowstyle="-",
        lw=0.6,
        color=MUT
    )
)

b.set_ylim(0.21, 0.27)
b.set_yticks([0.21, 0.23, 0.25, 0.27])
b.set_yticklabels(["0,21", "0,23", "0,25", "0,27"])

b.set_xticks([1, 20, 40, 60, 80, 100])

b.set_xlabel("Số vòng boosting")
b.set_ylabel("NDCG@10 trên Validation")

b.set_title(
    "(b) LightGBM theo số vòng boosting",
    fontsize=8,
    loc="left",
    color=INK
)

dinh_dang(b)
b.grid(axis="y", color="#e3e2dd", lw=0.5)

fig_b.subplots_adjust(
    left=0.19,
    right=0.98,
    top=0.9,
    bottom=0.2
)

fig_b.savefig(
    THU_MUC / "hinh3b_lightgbm_vong_boosting.png",
    dpi=300,
    facecolor="white"
)

plt.show()

#### CELL 42
# ==================================================
# HÌNH 3 – LỰA CHỌN THAM SỐ TRÊN VALIDATION
# (a) 10 tổ hợp trọng số Rule-Based tốt nhất
# (b) NDCG@10 của LightGBM theo số vòng boosting
# CHỈ ĐỌC DỮ LIỆU – KHÔNG GHI ĐÈ FILE NGUỒN
# ==================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")
THU_MUC = ROOT / "data" / "foodcom_processed"

plt.rcParams["font.family"] = "Times New Roman"

BL, INK, MUT = "#2a78d6", "#0b0b0b", "#52514e"
phay = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")

def dinh_dang(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#9a9992")
    ax.tick_params(colors=MUT, length=2, labelsize=6.8)
    ax.xaxis.label.set_color(MUT)
    ax.xaxis.label.set_fontsize(7)
    ax.yaxis.label.set_color(MUT)
    ax.yaxis.label.set_fontsize(7)
    ax.set_axisbelow(True)

# ---------- 1. ĐỌC DỮ LIỆU ----------

rb = pd.read_csv(
    THU_MUC / "toi_uu_trong_so_rule_based.csv"
)

top10 = rb.sort_values(
    "ndcg_10_validation",
    ascending=False,
    kind="stable"
).head(10)

lg = pd.read_csv(
    THU_MUC / "lua_chon_vong_lightgbm.csv"
).sort_values("so_vong")

dong_tot = lg.loc[lg["ndcg10_validation"].idxmax()]
vong_tot = int(dong_tot["so_vong"])
ndcg_tot = float(dong_tot["ndcg10_validation"])

# ---------- 2. TẠO HÌNH GỒM 2 BIỂU ĐỒ ----------

fig, ax = plt.subplots(
    1, 2,
    figsize=(7.2, 2.7),
    dpi=300,
    gridspec_kw={
        "width_ratios": [1.2, 1],
        "wspace": 0.52
    }
)

# ==================================================
# (a) 10 TỔ HỢP TRỌNG SỐ RULE-BASED
# ==================================================

a = ax[0]

for i, (_, r) in enumerate(top10.iterrows()):
    v = r["ndcg_10_validation"]

    a.barh(
        i,
        v * 1000,
        height=0.62,
        color=BL,
        edgecolor="white"
    )

    a.text(
        v * 1000 + 0.25,
        i,
        phay(v, 6),
        va="center",
        fontsize=5.8,
        color=INK
    )

a.set_yticks(range(len(top10)))

a.set_yticklabels(
    [
        f"{phay(r.w_nguyen_lieu)} / "
        f"{phay(r.w_thoi_gian)} / "
        f"{phay(r.w_dinh_duong)}"
        for r in top10.itertuples()
    ],
    fontsize=6
)

a.invert_yaxis()

# Giới hạn trục tự động để không cắt số liệu
gia_tri_max = top10["ndcg_10_validation"].max() * 1000
a.set_xlim(0, max(34, gia_tri_max * 1.30))

a.set_xticks([0, 10, 20, 30])
a.set_xticklabels(["0", "0,01", "0,02", "0,03"])

a.set_xlabel("NDCG@10 trên Validation")

a.set_ylabel(
    "Trọng số\n(nguyên liệu / thời gian / dinh dưỡng)",
    fontsize=6
)

a.set_title(
    "(a) 10 tổ hợp trọng số Rule-Based tốt nhất",
    fontsize=8,
    loc="left",
    color=INK
)

dinh_dang(a)
a.grid(axis="x", color="#e3e2dd", lw=0.5)

# ==================================================
# (b) LIGHTGBM THEO SỐ VÒNG BOOSTING
# ==================================================

b = ax[1]

b.plot(
    lg["so_vong"],
    lg["ndcg10_validation"],
    color=BL,
    lw=1.6,
    marker="o",
    ms=3,
    mfc=BL,
    mec="white",
    mew=0.6
)

b.plot(
    [vong_tot],
    [ndcg_tot],
    marker="o",
    ms=5.5,
    mfc=BL,
    mec=INK,
    mew=1.0,
    ls="none"
)

b.annotate(
    f"Vòng {vong_tot}: {phay(ndcg_tot, 6)}",
    xy=(vong_tot, ndcg_tot),
    xytext=(-8, 16),
    textcoords="offset points",
    ha="right",
    fontsize=6.2,
    color=INK,
    arrowprops=dict(
        arrowstyle="-",
        lw=0.6,
        color=MUT
    )
)

b.set_ylim(0.21, 0.27)
b.set_yticks([0.21, 0.23, 0.25, 0.27])
b.set_yticklabels(["0,21", "0,23", "0,25", "0,27"])

b.set_xticks([1, 20, 40, 60, 80, 100])

b.set_xlabel("Số vòng boosting")
b.set_ylabel("NDCG@10 trên Validation")

b.set_title(
    "(b) LightGBM theo số vòng boosting",
    fontsize=8,
    loc="left",
    color=INK
)

dinh_dang(b)
b.grid(axis="y", color="#e3e2dd", lw=0.5)

# ---------- 3. LƯU HÌNH CHUNG ----------

fig.subplots_adjust(
    left=0.17,
    right=0.98,
    top=0.87,
    bottom=0.20
)

DUONG_DAN_LUU = ROOT / "hinh3.png"

fig.savefig(
    DUONG_DAN_LUU,
    dpi=300,
    facecolor="white",
    bbox_inches="tight"
)

plt.show()

print("Đã lưu Hình 3 tại:", DUONG_DAN_LUU)
