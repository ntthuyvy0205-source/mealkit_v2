
#### CELL 2
import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")
FOODCOM = ROOT / "Foodcom"

recipes_path = FOODCOM / "recipes.csv"
reviews_path = FOODCOM / "reviews.csv"

print("Recipes tồn tại:", recipes_path.exists())
print("Reviews tồn tại:", reviews_path.exists())

# Đọc hai file CSV
recipes_fc = pd.read_csv(
    recipes_path,
    low_memory=False
)

reviews_fc = pd.read_csv(
    reviews_path,
    low_memory=False
)

print("\n===== FOODCOM RECIPES =====")
print("Số dòng:", len(recipes_fc))
print("Số cột:", len(recipes_fc.columns))
print("Tên cột:", recipes_fc.columns.tolist())

print("\n5 dòng đầu:")
print(
    recipes_fc.head().to_string(
        index=False,
        max_colwidth=40
    )
)

print("\n===== FOODCOM REVIEWS =====")
print("Số dòng:", len(reviews_fc))
print("Số cột:", len(reviews_fc.columns))
print("Tên cột:", reviews_fc.columns.tolist())

print("\n5 dòng đầu:")
print(
    reviews_fc.head().to_string(
        index=False,
        max_colwidth=40
    )
)


#### CELL 3
from pathlib import Path

# Đường dẫn lưu file
ROOT = Path(r"D:\Downloads\MealKit_DuLieu")
OUTPUT = ROOT / "data" / "foodcom_vietnamese"
OUTPUT.mkdir(parents=True, exist_ok=True)

# Đổi tên 28 cột Recipes
recipes_vi = recipes_fc.rename(columns={
    "RecipeId": "ma_cong_thuc",
    "Name": "ten_mon_an",
    "AuthorId": "ma_tac_gia",
    "AuthorName": "ten_tac_gia",
    "CookTime": "thoi_gian_nau",
    "PrepTime": "thoi_gian_chuan_bi",
    "TotalTime": "tong_thoi_gian",
    "DatePublished": "ngay_dang",
    "Description": "mo_ta",
    "Images": "hinh_anh",
    "RecipeCategory": "danh_muc_mon_an",
    "Keywords": "tu_khoa",
    "RecipeIngredientQuantities": "dinh_luong_nguyen_lieu",
    "RecipeIngredientParts": "nguyen_lieu",
    "AggregatedRating": "diem_danh_gia_trung_binh",
    "ReviewCount": "so_luot_danh_gia",
    "Calories": "calo",
    "FatContent": "chat_beo",
    "SaturatedFatContent": "chat_beo_bao_hoa",
    "CholesterolContent": "cholesterol",
    "SodiumContent": "natri",
    "CarbohydrateContent": "carbohydrate",
    "FiberContent": "chat_xo",
    "SugarContent": "duong",
    "ProteinContent": "protein",
    "RecipeServings": "so_khau_phan",
    "RecipeYield": "san_luong_mon_an",
    "RecipeInstructions": "huong_dan_che_bien"
})

# Đổi tên 8 cột Reviews
reviews_vi = reviews_fc.rename(columns={
    "ReviewId": "ma_danh_gia",
    "RecipeId": "ma_cong_thuc",
    "AuthorId": "ma_nguoi_dung",
    "AuthorName": "ten_nguoi_dung",
    "Rating": "diem_danh_gia",
    "Review": "noi_dung_danh_gia",
    "DateSubmitted": "ngay_danh_gia",
    "DateModified": "ngay_chinh_sua"
})

# Lưu thành file mới, không ghi đè dữ liệu gốc
recipes_vi.to_csv(
    OUTPUT / "cong_thuc_tieng_viet.csv",
    index=False,
    encoding="utf-8-sig"
)

reviews_vi.to_csv(
    OUTPUT / "danh_gia_tieng_viet.csv",
    index=False,
    encoding="utf-8-sig"
)

print("===== ĐỔI TÊN CỘT THÀNH CÔNG =====")

print("\nRECIPES:")
print("Số dòng:", len(recipes_vi))
print("Số cột:", len(recipes_vi.columns))
print(recipes_vi.columns.tolist())

print("\nREVIEWS:")
print("Số dòng:", len(reviews_vi))
print("Số cột:", len(reviews_vi.columns))
print(reviews_vi.columns.tolist())

print("\nĐã lưu tại:", OUTPUT)


#### CELL 4
import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

DATA_DIR = ROOT / "data" / "foodcom_vietnamese"

cong_thuc = pd.read_csv(
    DATA_DIR / "cong_thuc_tieng_viet.csv",
    low_memory=False
)

danh_gia = pd.read_csv(
    DATA_DIR / "danh_gia_tieng_viet.csv",
    low_memory=False
)

print("===== KIỂM TRA DỮ LIỆU TIẾNG VIỆT =====")

print("\nCÔNG THỨC")
print("Số dòng:", len(cong_thuc))
print("Số cột:", len(cong_thuc.columns))
print("Tên cột:", cong_thuc.columns.tolist())

print("\nĐÁNH GIÁ")
print("Số dòng:", len(danh_gia))
print("Số cột:", len(danh_gia.columns))
print("Tên cột:", danh_gia.columns.tolist())

assert len(cong_thuc) == 522517
assert len(danh_gia) == 1401982

assert cong_thuc["ma_cong_thuc"].is_unique
assert danh_gia["ma_danh_gia"].is_unique


# ===== KIỂM TRA BỔ SUNG BƯỚC 1 =====

# 1. Kiểm tra số cột
assert cong_thuc.shape[1] == 28, "Recipes sai số cột"
assert danh_gia.shape[1] == 8, "Reviews sai số cột"

# 2. Kiểm tra khóa chính không bị thiếu
assert cong_thuc["ma_cong_thuc"].notna().all(), \
    "Recipes có mã công thức bị thiếu"

assert danh_gia["ma_danh_gia"].notna().all(), \
    "Reviews có mã đánh giá bị thiếu"

# 3. Kiểm tra danh sách tên cột sau khi lưu
assert cong_thuc.columns.tolist() == recipes_vi.columns.tolist(), \
    "Tên cột Recipes không khớp"

assert danh_gia.columns.tolist() == reviews_vi.columns.tolist(), \
    "Tên cột Reviews không khớp"

# 4. So sánh toàn bộ dữ liệu trước và sau khi lưu CSV
pd.testing.assert_frame_equal(
    recipes_vi,
    cong_thuc,
    check_dtype=False,
    check_exact=False,
    rtol=1e-10,
    atol=1e-10
)

pd.testing.assert_frame_equal(
    reviews_vi,
    danh_gia,
    check_dtype=False,
    check_exact=False,
    rtol=1e-10,
    atol=1e-10
)

print("\n===== KIỂM TRA BỔ SUNG =====")
print("Số dòng và số cột: ĐẠT")
print("Khóa chính: ĐẠT")
print("Tên cột: ĐẠT")
print("Giá trị dữ liệu trước/sau lưu: ĐẠT")


#### CELL 6
print("\n===== 1. CÔNG THỨC =====")

print("Tổng số công thức:", len(cong_thuc))

print("\nDữ liệu thiếu:")
print(cong_thuc.isna().sum().to_string())

print("\nDòng trùng hoàn toàn:")
print(cong_thuc.duplicated().sum())

print("\nMã công thức trùng:")
print(cong_thuc["ma_cong_thuc"].duplicated().sum())

print("\n===== 2. ĐÁNH GIÁ =====")

print("Tổng số đánh giá:", len(danh_gia))

print("\nDữ liệu thiếu:")
print(danh_gia.isna().sum().to_string())

print("\nDòng trùng hoàn toàn:")
print(danh_gia.duplicated().sum())

print("\nMã đánh giá trùng:")
print(danh_gia["ma_danh_gia"].duplicated().sum())

print("\nCặp người dùng - công thức trùng:")
print(
    danh_gia.duplicated(
        subset=["ma_nguoi_dung", "ma_cong_thuc"]
    ).sum()
)

print("\n===== 3. KIỂM TRA LIÊN KẾT =====")

hop_le = danh_gia["ma_cong_thuc"].isin(
    cong_thuc["ma_cong_thuc"]
)

print("Đánh giá liên kết được:", hop_le.sum())
print("Đánh giá không liên kết:", (~hop_le).sum())
print("Tỷ lệ liên kết:", f"{hop_le.mean():.4%}")

print("\n===== 4. PHÂN BỐ ĐIỂM ĐÁNH GIÁ =====")

print(
    danh_gia["diem_danh_gia"]
    .value_counts()
    .sort_index()
    .to_string()
)


#### CELL 7
# ===== 5. KIỂM TRA MIỀN GIÁ TRỊ =====

print("\n===== 5. KIỂM TRA MIỀN GIÁ TRỊ =====")

cot_dinh_duong = [
    "calo",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

print("\nKiểm tra giá trị dinh dưỡng:")

for cot in cot_dinh_duong:
    gia_tri = pd.to_numeric(
        cong_thuc[cot],
        errors="coerce"
    )

    khong_hop_le = (
        cong_thuc[cot].notna()
        & gia_tri.isna()
    ).sum()

    gia_tri_am = (gia_tri < 0).sum()

    print(
        f"{cot}: "
        f"không phải số = {khong_hop_le}, "
        f"giá trị âm = {gia_tri_am}"
    )

# ===== 6. KIỂM TRA ĐIỂM ĐÁNH GIÁ =====

print("\n===== 6. KIỂM TRA ĐIỂM ĐÁNH GIÁ =====")

diem = pd.to_numeric(
    danh_gia["diem_danh_gia"],
    errors="coerce"
)

diem_sai = (~diem.isin([0, 1, 2, 3, 4, 5])).sum()

print("Điểm đánh giá không hợp lệ:", diem_sai)

# ===== 7. KIỂM TRA NGÀY THÁNG =====

print("\n===== 7. KIỂM TRA NGÀY THÁNG =====")

for ten_bang, df, cot in [
    ("Recipes", cong_thuc, "ngay_dang"),
    ("Reviews", danh_gia, "ngay_danh_gia"),
    ("Reviews", danh_gia, "ngay_chinh_sua")
]:
    ngay = pd.to_datetime(
        df[cot],
        errors="coerce",
        utc=True
    )

    print(
        f"{ten_bang} - {cot}: "
        f"không phân tích được = {ngay.isna().sum()}"
    )

print("\n===== HOÀN TẤT KIỂM TRA BỔ SUNG =====")


#### CELL 9

# ============================================================
# BƯỚC 3 – LÀM SẠCH VÀ LỌC CÔNG THỨC MEAL-KIT
# ============================================================

import pandas as pd
import numpy as np
import re
import json
from pathlib import Path

# ============================================================
# 3.1. ĐỌC DỮ LIỆU CÔNG THỨC
# ============================================================

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

INPUT = (
    ROOT / "data" / "foodcom_vietnamese"
    / "cong_thuc_tieng_viet.csv"
)

OUTPUT = ROOT / "data" / "foodcom_processed"

assert INPUT.exists(), f"Không tìm thấy file: {INPUT}"

cong_thuc = pd.read_csv(
    INPUT,
    low_memory=False
)

assert len(cong_thuc) == 522517
assert cong_thuc.shape[1] == 28
assert cong_thuc["ma_cong_thuc"].is_unique

# Tạo bản sao để xử lý
ct = cong_thuc.copy()

print("===== 3.1. ĐỌC DỮ LIỆU =====")
print("Số công thức:", len(ct))
print("Số cột ban đầu:", ct.shape[1])


# ============================================================
# 3.2. CHUYỂN THỜI GIAN ISO 8601 SANG PHÚT
# ============================================================

def chuyen_thoi_gian(value):

    if pd.isna(value):
        return np.nan

    text = str(value).strip().upper()

    match = re.fullmatch(
        r"P(?:(\d+)D)?"
        r"(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?",
        text
    )

    if not match:
        return np.nan

    if all(x is None for x in match.groups()):
        return np.nan

    ngay, gio, phut, giay = match.groups()

    return (
        int(ngay or 0) * 1440
        + int(gio or 0) * 60
        + int(phut or 0)
        + int(giay or 0) / 60
    )


ct["tong_thoi_gian_phut"] = (
    ct["tong_thoi_gian"].apply(chuyen_thoi_gian)
)


# ============================================================
# 3.3. CHUẨN HÓA DANH SÁCH NGUYÊN LIỆU
# ============================================================

def tach_nguyen_lieu(value):

    if pd.isna(value):
        return []

    text = str(value).strip()

    if not (
        text.startswith("c(")
        and text.endswith(")")
    ):
        return []

    # Tách danh sách nguyên liệu theo định dạng Food.com
    items = re.findall(
        r'"((?:\\.|[^"\\])*)"',
        text
    )

    return [
        item.strip().lower()
        for item in items
        if item.strip()
    ]


ct["danh_sach_nguyen_lieu"] = (
    ct["nguyen_lieu"].apply(tach_nguyen_lieu)
)

ct["so_nguyen_lieu"] = (
    ct["danh_sach_nguyen_lieu"].apply(len)
)

print("\n===== 3.2–3.3. CHUẨN HÓA =====")

print(
    "Thời gian 1–120 phút:",
    ct["tong_thoi_gian_phut"].between(1, 120).sum()
)

print(
    "Số nguyên liệu 2–20:",
    ct["so_nguyen_lieu"].between(2, 20).sum()
)



#### CELL 10

# ============================================================
# 3.4. LỌC CÔNG THỨC MEAL-KIT
# ============================================================

# Điều kiện 1: Thời gian 1–120 phút
dk_thoi_gian = (
    ct["tong_thoi_gian_phut"].between(1, 120)
)

# Điều kiện 2: Số nguyên liệu 2–20
dk_nguyen_lieu = (
    ct["so_nguyen_lieu"].between(2, 20)
)

# Điều kiện 3: Calories lớn hơn 0
dk_calo = ct["calo"].gt(0)

# Kết hợp đồng thời ba điều kiện
dieu_kien_loc = (
    dk_thoi_gian
    & dk_nguyen_lieu
    & dk_calo
)

cong_thuc_sach = (
    ct.loc[dieu_kien_loc].copy()
)

print("\n===== 3.4. KẾT QUẢ LỌC =====")

print("Công thức ban đầu:", len(ct))
print("Đạt điều kiện thời gian:", dk_thoi_gian.sum())
print("Đạt điều kiện nguyên liệu:", dk_nguyen_lieu.sum())
print("Đạt điều kiện calories:", dk_calo.sum())
print("Công thức sau lọc:", len(cong_thuc_sach))
print("Công thức bị loại:", len(ct) - len(cong_thuc_sach))


# ============================================================
# 3.5. XÂY DỰNG ĐẶC TRƯNG NGUYÊN LIỆU VÀ CALORIES
# ============================================================

# 1. Ghép danh sách nguyên liệu thành chuỗi văn bản
# Phục vụ xây dựng TF-IDF ở Bước 12

cong_thuc_sach["nguyen_lieu_text"] = (
    cong_thuc_sach["danh_sach_nguyen_lieu"]
    .apply(lambda ds: " ".join(ds))
)

# 2. Biến đổi calories bằng log1p
# Phục vụ xây dựng đặc trưng dinh dưỡng

cong_thuc_sach["calo_log"] = np.log1p(
    cong_thuc_sach["calo"]
)

print("\n===== 3.5. XÂY DỰNG ĐẶC TRƯNG =====")

print(
    "Số cột sau khi tạo đặc trưng:",
    cong_thuc_sach.shape[1]
)

print(
    "Nguyên liệu text thiếu:",
    cong_thuc_sach["nguyen_lieu_text"].isna().sum()
)

print(
    "Calories log thiếu:",
    cong_thuc_sach["calo_log"].isna().sum()
)




#### CELL 11
# ============================================================
# 3.6. KIỂM TRA TÍNH TOÀN VẸN
# ============================================================

assert len(cong_thuc_sach) == 447046
assert cong_thuc_sach.shape[1] == 33

assert cong_thuc_sach["ma_cong_thuc"].is_unique
assert cong_thuc_sach["ma_cong_thuc"].notna().all()

assert (
    cong_thuc_sach["tong_thoi_gian_phut"]
    .between(1, 120).all()
)

assert (
    cong_thuc_sach["so_nguyen_lieu"]
    .between(2, 20).all()
)

assert cong_thuc_sach["calo"].gt(0).all()

assert (
    cong_thuc_sach["nguyen_lieu_text"]
    .str.strip().ne("").all()
)

assert np.isfinite(
    cong_thuc_sach["calo_log"].to_numpy()
).all()

# Kiểm tra công thức biến đổi calories
assert np.allclose(
    cong_thuc_sach["calo_log"],
    np.log1p(cong_thuc_sach["calo"])
)

print("\n===== 3.6. KIỂM TRA TOÀN VẸN =====")
print("Số công thức: ĐẠT")
print("Số cột: ĐẠT")
print("Mã công thức: ĐẠT")
print("Ba điều kiện lọc: ĐẠT")
print("Đặc trưng nguyên liệu: ĐẠT")
print("Đặc trưng calories: ĐẠT")


# ============================================================
# 3.7. ĐỐI CHIẾU VỚI FILE ĐÃ LƯU
# ============================================================

file_hien_tai = OUTPUT / "cong_thuc_sach.csv"

if file_hien_tai.exists():

    cot_so_sanh = [
        "ma_cong_thuc",
        "tong_thoi_gian_phut",
        "so_nguyen_lieu",
        "calo"
    ]

    du_lieu_cu = pd.read_csv(
        file_hien_tai,
        usecols=cot_so_sanh,
        low_memory=False
    )

    du_lieu_moi = cong_thuc_sach[cot_so_sanh].copy()

    du_lieu_cu = (
        du_lieu_cu
        .sort_values("ma_cong_thuc")
        .reset_index(drop=True)
    )

    du_lieu_moi = (
        du_lieu_moi
        .sort_values("ma_cong_thuc")
        .reset_index(drop=True)
    )

    
    # Chuẩn hóa thứ tự cột trước khi so sánh
    du_lieu_cu = du_lieu_cu[cot_so_sanh]
    du_lieu_moi = du_lieu_moi[cot_so_sanh]

    # So sánh dữ liệu
    pd.testing.assert_frame_equal(
        du_lieu_cu,
        du_lieu_moi,
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-10
    )


    print("\n===== 3.7. ĐỐI CHIẾU FILE CŨ =====")
    print("Mã công thức và 3 giá trị kiểm tra: ĐẠT")
    print("File hiện tại được giữ nguyên.")

else:
    print("\nKhông tìm thấy file cũ để đối chiếu.")


#### CELL 12

# ============================================================
# 3.8. KIỂM TRA VÀ LƯU FILE CÔNG THỨC CHÍNH THỨC
# ============================================================

import json

OUTPUT.mkdir(parents=True, exist_ok=True)

file_chinh = OUTPUT / "cong_thuc_sach.csv"

# Chuẩn bị dữ liệu để lưu
du_lieu_luu = cong_thuc_sach.copy()

du_lieu_luu["danh_sach_nguyen_lieu"] = (
    du_lieu_luu["danh_sach_nguyen_lieu"]
    .apply(lambda ds: json.dumps(ds, ensure_ascii=False))
)

# Nếu file đã tồn tại, chỉ kiểm tra và không ghi đè
if file_chinh.exists():

    cot_da_luu = pd.read_csv(
        file_chinh, nrows=0
    ).columns.tolist()

    ma_da_luu = pd.read_csv(
        file_chinh,
        usecols=["ma_cong_thuc"]
    )

    assert cot_da_luu == du_lieu_luu.columns.tolist()
    assert len(ma_da_luu) == 447046
    assert ma_da_luu["ma_cong_thuc"].is_unique

    assert set(ma_da_luu["ma_cong_thuc"]) == set(
        du_lieu_luu["ma_cong_thuc"]
    )

    print("File chính đã tồn tại và đạt kiểm tra cấu trúc.")
    print("Không ghi đè file hiện tại.")

else:

    du_lieu_luu.to_csv(
        file_chinh,
        index=False,
        encoding="utf-8-sig"
    )

    print("Đã tạo file công thức sạch chính thức.")

print("\n===== HOÀN THÀNH BƯỚC 3 =====")
print("Đường dẫn:", file_chinh)
print("Số công thức:", len(du_lieu_luu))
print("Số cột:", du_lieu_luu.shape[1])


#### CELL 14
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 4.1 – ĐỌC VÀ KIỂM TRA DỮ LIỆU
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data"
)

# Đọc công thức sạch từ Bước 3
cong_thuc_sach = pd.read_csv(
    thu_muc / "foodcom_processed" / "cong_thuc_sach.csv",
    low_memory=False
)

# Đọc bảng đánh giá đã đổi tên tiếng Việt
danh_gia = pd.read_csv(
    thu_muc / "foodcom_vietnamese" / "danh_gia_tieng_viet.csv",
    low_memory=False
)

print("===== DỮ LIỆU BAN ĐẦU =====")

print("Số công thức sạch:", len(cong_thuc_sach))
print("Số đánh giá:", len(danh_gia))

print("\n===== KIỂM TRA KHÓA LIÊN KẾT =====")

print(
    "Mã công thức trùng trong bảng công thức:",
    cong_thuc_sach["ma_cong_thuc"].duplicated().sum()
)

print(
    "Mã công thức thiếu trong bảng đánh giá:",
    danh_gia["ma_cong_thuc"].isna().sum()
)

# Kiểm tra đánh giá thuộc công thức sạch
mask_lien_ket = danh_gia["ma_cong_thuc"].isin(
    cong_thuc_sach["ma_cong_thuc"]
)

print("\n===== KẾT QUẢ LIÊN KẾT =====")

print(
    "Đánh giá thuộc công thức sạch:",
    mask_lien_ket.sum()
)

print(
    "Đánh giá không thuộc công thức sạch:",
    (~mask_lien_ket).sum()
)

print(
    "Tỷ lệ liên kết:",
    f"{mask_lien_ket.mean():.2%}"
)

print("\n===== VÍ DỤ ĐÁNH GIÁ =====")

display(
    danh_gia[
        [
            "ma_danh_gia",
            "ma_cong_thuc",
            "ma_nguoi_dung",
            "diem_danh_gia",
            "ngay_danh_gia"
        ]
    ].head(5)
)


#### CELL 15
# ==================================================
# BƯỚC 4.1 – KIỂM TOÁN KHÓA LIÊN KẾT
# CHỈ ĐỌC – KHÔNG THAY ĐỔI HOẶC LƯU DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

DATA = ROOT / "data"

# 1. Đọc mã công thức gốc
ct_goc = pd.read_csv(
    DATA / "foodcom_vietnamese"
    / "cong_thuc_tieng_viet.csv",
    usecols=["ma_cong_thuc"]
)

# 2. Đọc mã công thức sạch
ct_sach = pd.read_csv(
    DATA / "foodcom_processed"
    / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc"]
)

# 3. Đọc mã đánh giá và mã công thức tương ứng
dg = pd.read_csv(
    DATA / "foodcom_vietnamese"
    / "danh_gia_tieng_viet.csv",
    usecols=["ma_danh_gia", "ma_cong_thuc"]
)

# 4. Kiểm tra khóa
assert ct_goc["ma_cong_thuc"].is_unique
assert ct_sach["ma_cong_thuc"].is_unique
assert dg["ma_danh_gia"].is_unique

assert ct_goc["ma_cong_thuc"].notna().all()
assert ct_sach["ma_cong_thuc"].notna().all()
assert dg["ma_cong_thuc"].notna().all()

# 5. Xác định khả năng liên kết
co_trong_goc = dg["ma_cong_thuc"].isin(
    ct_goc["ma_cong_thuc"]
)

co_trong_sach = dg["ma_cong_thuc"].isin(
    ct_sach["ma_cong_thuc"]
)

# 6. Phân loại đánh giá
khong_co_trong_goc = ~co_trong_goc

cong_thuc_bi_loc = (
    co_trong_goc & ~co_trong_sach
)

lien_ket_duoc = co_trong_sach

# 7. In kết quả
print("===== KIỂM TOÁN LIÊN KẾT BƯỚC 4.1 =====")

print("Công thức gốc:", len(ct_goc))
print("Công thức sạch:", len(ct_sach))
print("Tổng đánh giá:", len(dg))

print("\n===== PHÂN LOẠI ĐÁNH GIÁ =====")

print(
    "Không tồn tại công thức trong Recipes gốc:",
    khong_co_trong_goc.sum()
)

print(
    "Thuộc công thức bị loại ở Bước 3:",
    cong_thuc_bi_loc.sum()
)

print(
    "Liên kết được với công thức sạch:",
    lien_ket_duoc.sum()
)

print(
    "Không liên kết được với công thức sạch:",
    (~lien_ket_duoc).sum()
)

print(
    "Tỷ lệ liên kết với công thức sạch:",
    f"{lien_ket_duoc.mean():.4%}"
)

# 8. Kiểm tra không mất hoặc đếm trùng đánh giá
tong_phan_loai = (
    khong_co_trong_goc.sum()
    + cong_thuc_bi_loc.sum()
    + lien_ket_duoc.sum()
)

assert tong_phan_loai == len(dg)

assert set(ct_sach["ma_cong_thuc"]).issubset(
    set(ct_goc["ma_cong_thuc"])
)

print("\n===== KIỂM TRA TOÀN VẸN =====")
print("Tổng số đánh giá được phân loại:", tong_phan_loai)
print("Không mất hoặc đếm trùng đánh giá: ĐẠT")
print("Tập công thức sạch thuộc Recipes gốc: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 16
# ==========================================
# BƯỚC 4.2 – LIÊN KẾT VÀ KIỂM TRA THỜI GIAN
# ==========================================

import pandas as pd

# 1. Lấy mã công thức và ngày đăng
thong_tin_cong_thuc = cong_thuc_sach[
    ["ma_cong_thuc", "ngay_dang"]
].copy()

# 2. Ghép bảng đánh giá với công thức sạch
danh_gia_lien_ket = danh_gia.merge(
    thong_tin_cong_thuc,
    on="ma_cong_thuc",
    how="inner",
    validate="many_to_one"
)

# 3. Chuẩn hóa ngày tháng theo UTC
danh_gia_lien_ket["ngay_danh_gia"] = pd.to_datetime(
    danh_gia_lien_ket["ngay_danh_gia"],
    errors="coerce",
    utc=True
)

danh_gia_lien_ket["ngay_dang"] = pd.to_datetime(
    danh_gia_lien_ket["ngay_dang"],
    errors="coerce",
    utc=True
)

# 4. Kiểm tra tính hợp lệ về thời gian
ngay_hop_le = (
    danh_gia_lien_ket["ngay_danh_gia"].notna()
    & danh_gia_lien_ket["ngay_dang"].notna()
)

danh_gia_truoc_ngay_dang = (
    ngay_hop_le
    & (
        danh_gia_lien_ket["ngay_danh_gia"]
        < danh_gia_lien_ket["ngay_dang"]
    )
)

# 5. Thống kê
print("===== KẾT QUẢ BƯỚC 4.2 =====")

print(
    "Đánh giá liên kết được:",
    len(danh_gia_lien_ket)
)

print(
    "Đánh giá thiếu/ngày không hợp lệ:",
    (~ngay_hop_le).sum()
)

print(
    "Đánh giá trước ngày đăng công thức:",
    danh_gia_truoc_ngay_dang.sum()
)

print(
    "Đánh giá hợp lệ về thời gian:",
    (ngay_hop_le & ~danh_gia_truoc_ngay_dang).sum()
)

print("\n===== VÍ DỤ ĐÁNH GIÁ TRƯỚC NGÀY ĐĂNG =====")

display(
    danh_gia_lien_ket.loc[
        danh_gia_truoc_ngay_dang,
        [
            "ma_danh_gia",
            "ma_cong_thuc",
            "ma_nguoi_dung",
            "ngay_dang",
            "ngay_danh_gia"
        ]
    ].head(5)
)


#### CELL 17

# ===== KIỂM TOÁN BƯỚC 4.2 – THỜI GIAN =====
# Chỉ kiểm tra, KHÔNG thay đổi hoặc lưu dữ liệu

import pandas as pd

# Tính khoảng cách giữa ngày đánh giá và ngày đăng
chenh_lech_ngay = (
    danh_gia_lien_ket["ngay_danh_gia"]
    - danh_gia_lien_ket["ngay_dang"]
).dt.total_seconds() / 86400

truoc_ngay_dang = chenh_lech_ngay < 0
cung_thoi_diem = chenh_lech_ngay == 0
sau_ngay_dang = chenh_lech_ngay > 0

print("===== KIỂM TOÁN THỜI GIAN BƯỚC 4.2 =====")

print("Tổng đánh giá liên kết:", len(danh_gia_lien_ket))
print("Ngày không hợp lệ:", chenh_lech_ngay.isna().sum())
print("Đánh giá trước ngày đăng:", truoc_ngay_dang.sum())
print("Đánh giá cùng thời điểm:", cung_thoi_diem.sum())
print("Đánh giá sau ngày đăng:", sau_ngay_dang.sum())

print("\n===== CHÊNH LỆCH THỜI GIAN BẤT THƯỜNG =====")

if truoc_ngay_dang.any():
    ngay_am = -chenh_lech_ngay.loc[truoc_ngay_dang]

    print("Số ngày trước ngày đăng (độ lệch):")
    print(ngay_am.describe().to_string())

    print("\n5 trường hợp có chênh lệch lớn nhất:")

    vi_tri = ngay_am.nlargest(5).index

    print(
        danh_gia_lien_ket.loc[
            vi_tri,
            [
                "ma_danh_gia",
                "ma_cong_thuc",
                "ngay_dang",
                "ngay_danh_gia"
            ]
        ].to_string(index=False)
    )

print("\n===== KIỂM TRA TOÀN VẸN =====")

tong_nhom = (
    truoc_ngay_dang.sum()
    + cung_thoi_diem.sum()
    + sau_ngay_dang.sum()
    + chenh_lech_ngay.isna().sum()
)

assert tong_nhom == len(danh_gia_lien_ket)
assert danh_gia_lien_ket["ma_danh_gia"].is_unique

print("Phân loại đầy đủ:", "ĐẠT")
print("Mã đánh giá duy nhất:", "ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 18
# ==================================================
# BƯỚC 4.2.1 – PHÂN TÍCH ĐÁNH GIÁ BẤT THƯỜNG
# CHỈ KIỂM TRA – KHÔNG THAY ĐỔI DỮ LIỆU
# ==================================================

# 1. Xác định đánh giá trước ngày đăng
bat_thuong = danh_gia_lien_ket.loc[
    danh_gia_lien_ket["ngay_danh_gia"]
    < danh_gia_lien_ket["ngay_dang"]
].copy()

# 2. Thống kê theo từng công thức
thong_ke = (
    bat_thuong
    .groupby("ma_cong_thuc")
    .agg(
        so_danh_gia=("ma_danh_gia", "size"),
        ngay_dang=("ngay_dang", "first"),
        danh_gia_som_nhat=("ngay_danh_gia", "min"),
        danh_gia_muon_nhat=("ngay_danh_gia", "max")
    )
    .sort_values("so_danh_gia", ascending=False)
)

print("===== PHÂN TÍCH ĐÁNH GIÁ BẤT THƯỜNG =====")

print("Tổng đánh giá bất thường:", len(bat_thuong))
print("Số công thức bị ảnh hưởng:", len(thong_ke))

print(
    "Số công thức có từ 2 đánh giá bất thường:",
    (thong_ke["so_danh_gia"] >= 2).sum()
)

print("\n===== 10 CÔNG THỨC CÓ NHIỀU BẤT THƯỜNG NHẤT =====")

print(thong_ke.head(10).to_string())

print("\n===== MỨC ĐỘ TẬP TRUNG =====")

print(
    "Đánh giá bất thường thuộc Top 10 công thức:",
    thong_ke["so_danh_gia"].head(10).sum()
)

print(
    "Tỷ lệ tập trung Top 10:",
    f"{thong_ke['so_danh_gia'].head(10).sum() / len(bat_thuong):.2%}"
)

print("\n===== KIỂM TRA CÔNG THỨC 134437 =====")

if 134437 in thong_ke.index:
    print(thong_ke.loc[[134437]].to_string())
else:
    print("Không có công thức 134437 trong nhóm bất thường")

print("\nKHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 19

# ==================================================
# BƯỚC 4.3 – KIỂM TRA FILE ĐÁNH GIÁ LIÊN KẾT
# CHỈ ĐỌC – KHÔNG GHI ĐÈ DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

file_chinh = (
    ROOT / "data"
    / "foodcom_processed"
    / "danh_gia_lien_ket.csv"
)

assert file_chinh.exists(), "Không tìm thấy file chính"

# 1. Tính lại kết quả lọc từ Bước 4.2
mask_hop_le = (
    danh_gia_lien_ket["ngay_danh_gia"].notna()
    & danh_gia_lien_ket["ngay_dang"].notna()
    & (
        danh_gia_lien_ket["ngay_danh_gia"]
        >= danh_gia_lien_ket["ngay_dang"]
    )
)

du_lieu_moi = (
    danh_gia_lien_ket.loc[mask_hop_le].copy()
)

# 2. Đọc file hiện tại
du_lieu_cu = pd.read_csv(
    file_chinh,
    low_memory=False
)

print("===== KIỂM TRA CẤU TRÚC =====")
print("Kết quả lọc mới:", len(du_lieu_moi))
print("Số đánh giá trong file:", len(du_lieu_cu))
print("Số cột trong file:", du_lieu_cu.shape[1])

assert du_lieu_moi.shape == (1193724, 9)
assert du_lieu_cu.shape == (1193724, 9)

assert set(du_lieu_cu.columns) == set(
    du_lieu_moi.columns
)

# 3. Chuẩn hóa thời gian để đối chiếu
for df in [du_lieu_cu, du_lieu_moi]:
    for cot in ["ngay_danh_gia", "ngay_dang"]:
        df[cot] = pd.to_datetime(
            df[cot],
            errors="coerce",
            utc=True
        )

    assert df["ngay_danh_gia"].notna().all()
    assert df["ngay_dang"].notna().all()
    assert df["ma_danh_gia"].is_unique

# 4. Sắp xếp cùng thứ tự
du_lieu_cu = (
    du_lieu_cu
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

du_lieu_moi = (
    du_lieu_moi
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

# 5. Đưa về cùng thứ tự cột
du_lieu_cu = du_lieu_cu[
    du_lieu_moi.columns
]

# 6. So sánh toàn bộ 9 cột
pd.testing.assert_frame_equal(
    du_lieu_cu,
    du_lieu_moi,
    check_dtype=False,
    check_exact=False,
    rtol=1e-10,
    atol=1e-10
)

print("\n===== KẾT QUẢ ĐỐI CHIẾU =====")
print("Tổng số đánh giá: ĐẠT")
print("Số cột: ĐẠT")
print("Mã đánh giá duy nhất: ĐẠT")
print("Toàn bộ 9 cột dữ liệu: KHỚP")

# 7. Kiểm tra thời gian sau lọc
so_sai = (
    du_lieu_cu["ngay_danh_gia"]
    < du_lieu_cu["ngay_dang"]
).sum()

assert so_sai == 0

print("Đánh giá trước ngày đăng còn lại:", so_sai)
print("\nBƯỚC 4.3: KIỂM TRA HOÀN TẤT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 20
# ==========================================
# BƯỚC 4.3 – LỌC VÀ LƯU ĐÁNH GIÁ LIÊN KẾT
# ==========================================

import pandas as pd
from pathlib import Path

# 1. Giữ các đánh giá hợp lệ về thời gian
mask_hop_le = (
    danh_gia_lien_ket["ngay_danh_gia"].notna()
    & danh_gia_lien_ket["ngay_dang"].notna()
    & (
        danh_gia_lien_ket["ngay_danh_gia"]
        >= danh_gia_lien_ket["ngay_dang"]
    )
)

danh_gia_lien_ket_sach = (
    danh_gia_lien_ket.loc[mask_hop_le].copy()
)

# 2. Kiểm tra kết quả
print("===== KIỂM TRA SAU LỌC =====")

print(
    "Đánh giá trước lọc:",
    len(danh_gia_lien_ket)
)

print(
    "Đánh giá sau lọc:",
    len(danh_gia_lien_ket_sach)
)

print(
    "Đánh giá bị loại:",
    len(danh_gia_lien_ket)
    - len(danh_gia_lien_ket_sach)
)

print(
    "Đánh giá còn sai thứ tự thời gian:",
    (
        danh_gia_lien_ket_sach["ngay_danh_gia"]
        < danh_gia_lien_ket_sach["ngay_dang"]
    ).sum()
)

# 3. Kiểm tra bắt buộc trước khi lưu
assert len(danh_gia_lien_ket_sach) == 1193724

assert (
    danh_gia_lien_ket_sach["ngay_danh_gia"]
    >= danh_gia_lien_ket_sach["ngay_dang"]
).all()

assert danh_gia_lien_ket_sach[
    "ma_cong_thuc"
].isin(
    cong_thuc_sach["ma_cong_thuc"]
).all()


# 4. KIỂM TRA VÀ LƯU FILE AN TOÀN

from pathlib import Path
import pandas as pd

thu_muc_luu = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

thu_muc_luu.mkdir(parents=True, exist_ok=True)

duong_dan_luu = thu_muc_luu / "danh_gia_lien_ket.csv"

# Chỉ tạo file khi chưa tồn tại
if not duong_dan_luu.exists():

    danh_gia_lien_ket_sach.to_csv(
        duong_dan_luu,
        index=False,
        encoding="utf-8-sig",
        mode="x"
    )

    print("Đã tạo file đánh giá liên kết.")

else:
    print("File chính đã tồn tại. Không ghi đè.")

# 5. ĐỐI CHIẾU DỮ LIỆU ĐÃ LƯU

kiem_tra = pd.read_csv(
    duong_dan_luu,
    low_memory=False
)

du_lieu_moi = danh_gia_lien_ket_sach.copy()

assert kiem_tra.shape == (1193724, 9)
assert du_lieu_moi.shape == (1193724, 9)

assert set(kiem_tra.columns) == set(du_lieu_moi.columns)

# Chuẩn hóa kiểu thời gian
for df in [kiem_tra, du_lieu_moi]:
    for cot in ["ngay_danh_gia", "ngay_dang"]:
        df[cot] = pd.to_datetime(
            df[cot],
            errors="coerce",
            utc=True
        )

    assert df["ngay_danh_gia"].notna().all()
    assert df["ngay_dang"].notna().all()
    assert df["ma_danh_gia"].is_unique

# Sắp xếp cùng thứ tự bản ghi
kiem_tra = (
    kiem_tra
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

du_lieu_moi = (
    du_lieu_moi
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

# Chuẩn hóa thứ tự cột
kiem_tra = kiem_tra[du_lieu_moi.columns]

# So sánh toàn bộ dữ liệu
pd.testing.assert_frame_equal(
    kiem_tra,
    du_lieu_moi,
    check_dtype=False,
    check_exact=False,
    rtol=1e-10,
    atol=1e-10
)

# Kiểm tra thứ tự thời gian
assert (
    kiem_tra["ngay_danh_gia"]
    >= kiem_tra["ngay_dang"]
).all()

print("\n===== HOÀN THÀNH BƯỚC 4 =====")
print("Đường dẫn:", duong_dan_luu)
print("Số đánh giá:", len(kiem_tra))
print("Số cột:", kiem_tra.shape[1])
print("Mã đánh giá trùng:", 0)
print("Toàn bộ 9 cột: KHỚP")
print("Thứ tự thời gian: ĐẠT")
print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")


#### CELL 22
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 5.1 – KIỂM TRA TƯƠNG TÁC NGƯỜI DÙNG
# ==========================================

duong_dan = Path(
    r"D:\Downloads\MealKit_DuLieu\data"
    r"\foodcom_processed\danh_gia_lien_ket.csv"
)

tuong_tac = pd.read_csv(
    duong_dan,
    low_memory=False
)

print("===== THỐNG KÊ TƯƠNG TÁC =====")

print("Tổng đánh giá:", len(tuong_tac))

print(
    "Số người dùng:",
    tuong_tac["ma_nguoi_dung"].nunique()
)

print(
    "Số công thức được đánh giá:",
    tuong_tac["ma_cong_thuc"].nunique()
)

print("\n===== PHÂN PHỐI ĐIỂM ĐÁNH GIÁ =====")

print(
    tuong_tac["diem_danh_gia"]
    .value_counts(dropna=False)
    .sort_index()
)

print("\n===== KIỂM TRA TRÙNG LẶP =====")

print(
    "Mã đánh giá trùng:",
    tuong_tac["ma_danh_gia"].duplicated().sum()
)

print(
    "Cặp người dùng – công thức trùng:",
    tuong_tac.duplicated(
        subset=["ma_nguoi_dung", "ma_cong_thuc"]
    ).sum()
)

print(
    "Mã người dùng thiếu:",
    tuong_tac["ma_nguoi_dung"].isna().sum()
)

print(
    "Điểm đánh giá thiếu:",
    tuong_tac["diem_danh_gia"].isna().sum()
)


#### CELL 23
import pandas as pd
import numpy as np

# ==========================================
# BƯỚC 5.2 – TẠO NHÃN TƯƠNG TÁC
# ==========================================

tuong_tac_sach = tuong_tac.copy()

# Kiểm tra thang điểm hợp lệ
diem_hop_le = tuong_tac_sach[
    "diem_danh_gia"
].isin([0, 1, 2, 3, 4, 5])

print("===== KIỂM TRA THANG ĐIỂM =====")
print("Điểm ngoài khoảng 0–5:", (~diem_hop_le).sum())

# Chỉ giữ các bản ghi có điểm hợp lệ
tuong_tac_sach = tuong_tac_sach.loc[
    diem_hop_le
].copy()

# Tạo nhãn:
# 4–5: tích cực
# 1–3: không tích cực
# 0: không xác định
tuong_tac_sach["thich"] = np.select(
    [
        tuong_tac_sach["diem_danh_gia"].isin([4, 5]),
        tuong_tac_sach["diem_danh_gia"].isin([1, 2, 3])
    ],
    [1, 0],
    default=np.nan
)

# Chuẩn hóa kiểu dữ liệu thời gian
tuong_tac_sach["ngay_danh_gia"] = pd.to_datetime(
    tuong_tac_sach["ngay_danh_gia"],
    errors="coerce",
    utc=True
)

# ==========================================
# KIỂM TRA KẾT QUẢ
# ==========================================

print("\n===== PHÂN PHỐI NHÃN =====")

print(
    tuong_tac_sach["thich"]
    .value_counts(dropna=False)
    .sort_index()
)

print("\n===== THỐNG KÊ SAU XỬ LÝ =====")

print("Tổng tương tác:", len(tuong_tac_sach))

print(
    "Tương tác tích cực:",
    (tuong_tac_sach["thich"] == 1).sum()
)

print(
    "Tương tác không tích cực:",
    (tuong_tac_sach["thich"] == 0).sum()
)

print(
    "Tương tác chưa xác định:",
    tuong_tac_sach["thich"].isna().sum()
)

print(
    "Ngày đánh giá không hợp lệ:",
    tuong_tac_sach["ngay_danh_gia"].isna().sum()
)

print(
    "Cặp người dùng – công thức trùng:",
    tuong_tac_sach.duplicated(
        subset=["ma_nguoi_dung", "ma_cong_thuc"]
    ).sum()
)

display(
    tuong_tac_sach[
        [
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "diem_danh_gia",
            "thich",
            "ngay_danh_gia"
        ]
    ].head(10)
)


#### CELL 24

# ==========================================
# KIỂM TOÁN BƯỚC 5.2 – KIỂM TRA NHÃN
# CHỈ KIỂM TRA, KHÔNG GHI FILE
# ==========================================

import pandas as pd

print("===== KIỂM TOÁN GÁN NHÃN =====")

# 1. Kiểm tra số lượng bản ghi
assert len(tuong_tac_sach) == 1193724

# 2. Kiểm tra nhãn tích cực
sai_tich_cuc = (
    tuong_tac_sach["diem_danh_gia"].isin([4, 5])
    & (tuong_tac_sach["thich"] != 1)
).sum()

# 3. Kiểm tra nhãn không tích cực
sai_khong_tich_cuc = (
    tuong_tac_sach["diem_danh_gia"].isin([1, 2, 3])
    & (tuong_tac_sach["thich"] != 0)
).sum()

# 4. Kiểm tra nhãn chưa xác định
sai_chua_xac_dinh = (
    tuong_tac_sach["diem_danh_gia"].eq(0)
    & tuong_tac_sach["thich"].notna()
).sum()

print("Gán sai nhãn 4–5 sao:", sai_tich_cuc)
print("Gán sai nhãn 1–3 sao:", sai_khong_tich_cuc)
print("Gán sai nhãn 0 sao:", sai_chua_xac_dinh)

# 5. Kiểm tra phân bố nhãn
print("\n===== PHÂN BỐ NHÃN =====")

print(
    tuong_tac_sach["thich"]
    .value_counts(dropna=False)
    .sort_index()
)

# 6. Kiểm tra thời gian và trùng lặp
print("\n===== KIỂM TRA TOÀN VẸN =====")

print(
    "Ngày đánh giá không hợp lệ:",
    tuong_tac_sach["ngay_danh_gia"].isna().sum()
)

print(
    "Cặp người dùng – công thức trùng:",
    tuong_tac_sach.duplicated(
        subset=["ma_nguoi_dung", "ma_cong_thuc"]
    ).sum()
)

# 7. Kiểm tra bắt buộc
assert sai_tich_cuc == 0
assert sai_khong_tich_cuc == 0
assert sai_chua_xac_dinh == 0

assert tuong_tac_sach["ngay_danh_gia"].notna().all()

print("\nBƯỚC 5.2: KIỂM TOÁN HOÀN TẤT")
print("KHÔNG GHI ĐÈ DỮ LIỆU")


#### CELL 26

# ==================================================
# KIỂM TOÁN BƯỚC 5.3 – FILE TƯƠNG TÁC SẠCH
# CHỈ ĐỌC – KHÔNG GHI ĐÈ DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

file_chinh = (
    ROOT / "data"
    / "foodcom_processed"
    / "tuong_tac_sach.csv"
)

# 1. Kiểm tra file tồn tại
assert file_chinh.exists(), "Không tìm thấy file tương tác sạch"

# 2. Đọc file hiện tại
du_lieu_cu = pd.read_csv(
    file_chinh,
    low_memory=False
)

# 3. Lấy dữ liệu vừa xử lý ở Bước 5.2
du_lieu_moi = tuong_tac_sach.copy()

print("===== KIỂM TRA CẤU TRÚC =====")

print("Tương tác vừa xử lý:", len(du_lieu_moi))
print("Tương tác trong file:", len(du_lieu_cu))
print("Số cột trong file:", du_lieu_cu.shape[1])

assert du_lieu_moi.shape == (1193724, 10)
assert du_lieu_cu.shape == (1193724, 10)

assert set(du_lieu_cu.columns) == set(
    du_lieu_moi.columns
)

# 4. Chuẩn hóa thời gian để so sánh
for df in [du_lieu_cu, du_lieu_moi]:

    for cot in ["ngay_danh_gia", "ngay_dang"]:
        df[cot] = pd.to_datetime(
            df[cot],
            errors="coerce",
            utc=True
        )

        assert df[cot].notna().all()

    assert df["ma_danh_gia"].is_unique

# 5. Sắp xếp theo mã đánh giá
du_lieu_cu = (
    du_lieu_cu
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

du_lieu_moi = (
    du_lieu_moi
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

# 6. Chuẩn hóa thứ tự cột
du_lieu_cu = du_lieu_cu[
    du_lieu_moi.columns
]

# 7. So sánh toàn bộ 10 cột
pd.testing.assert_frame_equal(
    du_lieu_cu,
    du_lieu_moi,
    check_dtype=False,
    check_exact=False,
    rtol=1e-10,
    atol=1e-10
)

# 8. Kiểm tra phân bố nhãn
print("\n===== KIỂM TRA PHÂN BỐ NHÃN =====")

print(
    du_lieu_cu["thich"]
    .value_counts(dropna=False)
    .sort_index()
)

assert (du_lieu_cu["thich"] == 1).sum() == 1060935
assert (du_lieu_cu["thich"] == 0).sum() == 70231
assert du_lieu_cu["thich"].isna().sum() == 62558

# 9. Kết quả kiểm toán
print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 5.3 =====")

print("Tổng tương tác: ĐẠT")
print("Số cột: ĐẠT")
print("Mã đánh giá duy nhất: ĐẠT")
print("Phân bố nhãn: ĐẠT")
print("Toàn bộ 10 cột dữ liệu: KHỚP")

print("\nKHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 27

# ==================================================
# BƯỚC 5.3 – KIỂM TRA VÀ LƯU TƯƠNG TÁC SẠCH
# ==================================================

from pathlib import Path
import pandas as pd

thu_muc_luu = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

thu_muc_luu.mkdir(parents=True, exist_ok=True)

duong_dan_luu = thu_muc_luu / "tuong_tac_sach.csv"

# ==================================================
# 1. KIỂM TRA DỮ LIỆU TRƯỚC KHI LƯU
# ==================================================

assert tuong_tac_sach.shape == (1193724, 10)
assert tuong_tac_sach["ma_danh_gia"].is_unique
assert tuong_tac_sach["ngay_danh_gia"].notna().all()
assert tuong_tac_sach["ngay_dang"].notna().all()

assert (
    tuong_tac_sach["thich"].isin([0, 1])
    | tuong_tac_sach["thich"].isna()
).all()

assert (tuong_tac_sach["thich"] == 1).sum() == 1060935
assert (tuong_tac_sach["thich"] == 0).sum() == 70231
assert tuong_tac_sach["thich"].isna().sum() == 62558

# ==================================================
# 2. LƯU AN TOÀN – KHÔNG GHI ĐÈ FILE CŨ
# ==================================================

if duong_dan_luu.exists():

    print("File chính đã tồn tại. Không ghi đè.")

else:

    tuong_tac_sach.to_csv(
        duong_dan_luu,
        index=False,
        encoding="utf-8-sig",
        mode="x"
    )

    print("Đã tạo file tương tác sạch.")

# ==================================================
# 3. ĐỌC LẠI VÀ ĐỐI CHIẾU TOÀN BỘ DỮ LIỆU
# ==================================================

kiem_tra = pd.read_csv(
    duong_dan_luu,
    low_memory=False
)

du_lieu_moi = tuong_tac_sach.copy()

assert kiem_tra.shape == (1193724, 10)
assert set(kiem_tra.columns) == set(du_lieu_moi.columns)

# Chuẩn hóa thời gian
for df in [kiem_tra, du_lieu_moi]:

    for cot in ["ngay_danh_gia", "ngay_dang"]:

        df[cot] = pd.to_datetime(
            df[cot],
            errors="coerce",
            utc=True
        )

        assert df[cot].notna().all()

    assert df["ma_danh_gia"].is_unique

# Sắp xếp và chuẩn hóa thứ tự cột
kiem_tra = (
    kiem_tra
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

du_lieu_moi = (
    du_lieu_moi
    .sort_values("ma_danh_gia")
    .reset_index(drop=True)
)

kiem_tra = kiem_tra[du_lieu_moi.columns]

# So sánh toàn bộ 10 cột
pd.testing.assert_frame_equal(
    kiem_tra,
    du_lieu_moi,
    check_dtype=False,
    check_exact=False,
    rtol=1e-10,
    atol=1e-10
)

# ==================================================
# 4. KIỂM TRA KẾT QUẢ CUỐI CÙNG
# ==================================================

print("\n===== HOÀN THÀNH BƯỚC 5 =====")

print("Đường dẫn:", duong_dan_luu)
print("Số tương tác:", len(kiem_tra))
print("Số cột:", kiem_tra.shape[1])

print(
    "Số người dùng:",
    kiem_tra["ma_nguoi_dung"].nunique()
)

print(
    "Số công thức:",
    kiem_tra["ma_cong_thuc"].nunique()
)

print(
    "Mã đánh giá trùng:",
    kiem_tra["ma_danh_gia"].duplicated().sum()
)

print("\nPhân phối nhãn:")
print(
    kiem_tra["thich"]
    .value_counts(dropna=False)
    .sort_index()
)

print("\nToàn bộ 10 cột dữ liệu: KHỚP")
print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")


#### CELL 31
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 6.1 – XÁC ĐỊNH MỐC CHIA THEO THỜI GIAN
# ==========================================

duong_dan = Path(
    r"D:\Downloads\MealKit_DuLieu\data"
    r"\foodcom_processed\tuong_tac_sach.csv"
)

# 1. Đọc dữ liệu tương tác sạch
tuong_tac_sach = pd.read_csv(
    duong_dan,
    low_memory=False
)

# 2. Chuẩn hóa thời gian
tuong_tac_sach["ngay_danh_gia"] = pd.to_datetime(
    tuong_tac_sach["ngay_danh_gia"],
    errors="coerce",
    utc=True
)

assert tuong_tac_sach["ngay_danh_gia"].notna().all()

# 3. Sắp xếp từ cũ đến mới
tuong_tac_theo_thoi_gian = (
    tuong_tac_sach
    .sort_values(["ngay_danh_gia", "ma_danh_gia"])
    .reset_index(drop=True)
)

# 4. Xác định vị trí phân chia
tong = len(tuong_tac_theo_thoi_gian)

vi_tri_train = int(tong * 0.70)
vi_tri_validation = int(tong * 0.85)

# 5. Xác định mốc thời gian
moc_train = tuong_tac_theo_thoi_gian.loc[
    vi_tri_train, "ngay_danh_gia"
]

moc_validation = tuong_tac_theo_thoi_gian.loc[
    vi_tri_validation, "ngay_danh_gia"
]

# 6. Thống kê
print("===== PHÂN BỐ THỜI GIAN =====")

print("Tổng tương tác:", tong)

print(
    "Ngày sớm nhất:",
    tuong_tac_theo_thoi_gian["ngay_danh_gia"].min()
)

print(
    "Ngày muộn nhất:",
    tuong_tac_theo_thoi_gian["ngay_danh_gia"].max()
)

print("\n===== MỐC CHIA DỰ KIẾN =====")

print("Mốc Train / Validation:", moc_train)
print("Mốc Validation / Test:", moc_validation)

print("\n===== QUY MÔ MỤC TIÊU =====")

print("Train:", vi_tri_train)
print(
    "Validation:",
    vi_tri_validation - vi_tri_train
)
print("Test:", tong - vi_tri_validation)

print("\n===== TƯƠNG TÁC THEO NĂM =====")

print(
    tuong_tac_theo_thoi_gian["ngay_danh_gia"]
    .dt.year
    .value_counts()
    .sort_index()
    .to_string()
)


#### CELL 32

# ==================================================
# KIỂM TOÁN BƯỚC 6.1 – MỐC CHIA THỜI GIAN
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd
from pathlib import Path

ROOT = Path(r"D:\Downloads\MealKit_DuLieu")

file_nguon = (
    ROOT / "data" / "foodcom_processed"
    / "tuong_tac_sach.csv"
)

# 1. Đọc dữ liệu cần kiểm toán
kt6 = pd.read_csv(
    file_nguon,
    usecols=["ma_danh_gia", "ngay_danh_gia"]
)

kt6["ngay_danh_gia"] = pd.to_datetime(
    kt6["ngay_danh_gia"],
    errors="coerce",
    utc=True
)

assert len(kt6) == 1193724
assert kt6["ngay_danh_gia"].notna().all()
assert kt6["ma_danh_gia"].is_unique

# 2. Sắp xếp giống Ô mã 26
kt6 = (
    kt6.sort_values(
        ["ngay_danh_gia", "ma_danh_gia"]
    )
    .reset_index(drop=True)
)

tong = len(kt6)

vi_tri_train = int(tong * 0.70)
vi_tri_val = int(tong * 0.85)

moc_train_kt = kt6.loc[
    vi_tri_train, "ngay_danh_gia"
]

moc_val_kt = kt6.loc[
    vi_tri_val, "ngay_danh_gia"
]

print("===== KIỂM TRA MỐC THỜI GIAN =====")

print("Tổng tương tác:", tong)
print("Vị trí chia Train:", vi_tri_train)
print("Vị trí chia Validation:", vi_tri_val)

print("\nMốc Train / Validation:", moc_train_kt)
print("Mốc Validation / Test:", moc_val_kt)

# 3. Kiểm tra timestamp ở hai ranh giới
print("\n===== KIỂM TRA RANH GIỚI =====")

thoi_gian_truoc_train = kt6.loc[
    vi_tri_train - 1, "ngay_danh_gia"
]

thoi_gian_truoc_val = kt6.loc[
    vi_tri_val - 1, "ngay_danh_gia"
]

trung_moc_train = (
    thoi_gian_truoc_train == moc_train_kt
)

trung_moc_val = (
    thoi_gian_truoc_val == moc_val_kt
)

print("Trùng timestamp tại mốc Train:", trung_moc_train)
print("Trùng timestamp tại mốc Validation:", trung_moc_val)

# 4. Tính số tương tác theo các điều kiện thực tế
n_train = (
    kt6["ngay_danh_gia"] < moc_train_kt
).sum()

n_val = (
    (kt6["ngay_danh_gia"] >= moc_train_kt)
    & (kt6["ngay_danh_gia"] < moc_val_kt)
).sum()

n_test = (
    kt6["ngay_danh_gia"] >= moc_val_kt
).sum()

print("\n===== KIỂM TRA QUY MÔ THỰC TẾ =====")

print("Train:", n_train)
print("Validation:", n_val)
print("Test:", n_test)
print("Tổng sau chia:", n_train + n_val + n_test)

# 5. Kiểm tra toàn vẹn
assert moc_train_kt < moc_val_kt
assert n_train + n_val + n_test == tong

print("\nPhân chia đầy đủ: ĐẠT")

if not trung_moc_train and not trung_moc_val:
    print("Không cắt ngang timestamp: ĐẠT")
else:
    print("CẢNH BÁO: Có timestamp trùng tại ranh giới")

print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 33
# ==========================================
# BƯỚC 6.2 – CHIA TRAIN / VALIDATION / TEST
# ==========================================

import pandas as pd

# 1. Chia theo hai mốc thời gian đã xác định
train = tuong_tac_theo_thoi_gian.loc[
    tuong_tac_theo_thoi_gian["ngay_danh_gia"] < moc_train
].copy()

validation = tuong_tac_theo_thoi_gian.loc[
    (tuong_tac_theo_thoi_gian["ngay_danh_gia"] >= moc_train)
    & (tuong_tac_theo_thoi_gian["ngay_danh_gia"] < moc_validation)
].copy()

test = tuong_tac_theo_thoi_gian.loc[
    tuong_tac_theo_thoi_gian["ngay_danh_gia"] >= moc_validation
].copy()

# 2. Thống kê quy mô
tong = len(tuong_tac_theo_thoi_gian)

bang_chia = pd.DataFrame({
    "tap_du_lieu": ["Train", "Validation", "Test"],
    "so_tuong_tac": [
        len(train),
        len(validation),
        len(test)
    ]
})

bang_chia["ty_le_pct"] = (
    bang_chia["so_tuong_tac"] / tong * 100
).round(2)

print("===== KẾT QUẢ CHIA DỮ LIỆU =====")
print(bang_chia.to_string(index=False))

# 3. Kiểm tra tổng số tương tác
print("\n===== KIỂM TRA TÍNH TOÀN VẸN =====")

print("Tổng ban đầu:", tong)

print(
    "Tổng sau chia:",
    len(train) + len(validation) + len(test)
)

# 4. Kiểm tra không chồng lấn thời gian
assert train["ngay_danh_gia"].max() < validation["ngay_danh_gia"].min()
assert validation["ngay_danh_gia"].max() < test["ngay_danh_gia"].min()

# 5. Kiểm tra không trùng mã đánh giá
assert (
    len(train) + len(validation) + len(test)
    == tong
)

assert not (
    set(train["ma_danh_gia"])
    & set(validation["ma_danh_gia"])
)

assert not (
    set(validation["ma_danh_gia"])
    & set(test["ma_danh_gia"])
)

assert not (
    set(train["ma_danh_gia"])
    & set(test["ma_danh_gia"])
)

print("Không chồng lấn thời gian: ĐẠT")
print("Không trùng tương tác giữa các tập: ĐẠT")

# 6. Thống kê người dùng và công thức
print("\n===== THỐNG KÊ TỪNG TẬP =====")

for ten, df in [
    ("Train", train),
    ("Validation", validation),
    ("Test", test)
]:
    print(f"\n{ten}")
    print("Số tương tác:", len(df))
    print("Số người dùng:", df["ma_nguoi_dung"].nunique())
    print("Số công thức:", df["ma_cong_thuc"].nunique())
    print("Số tương tác tích cực:", (df["thich"] == 1).sum())
    print("Ngày đầu:", df["ngay_danh_gia"].min())
    print("Ngày cuối:", df["ngay_danh_gia"].max())


#### CELL 34

# ==================================================
# KIỂM TOÁN BƯỚC 6.2 – TÍNH ĐỘC LẬP CỦA BA TẬP
# CHỈ KIỂM TRA – KHÔNG LƯU HOẶC GHI ĐÈ FILE
# ==================================================

# 1. Lấy mã đánh giá từng tập
id_train = set(train["ma_danh_gia"])
id_val = set(validation["ma_danh_gia"])
id_test = set(test["ma_danh_gia"])

id_goc = set(
    tuong_tac_theo_thoi_gian["ma_danh_gia"]
)

# 2. Kiểm tra trùng tương tác giữa các tập
trung_train_val = len(id_train & id_val)
trung_train_test = len(id_train & id_test)
trung_val_test = len(id_val & id_test)

print("===== KIỂM TRA TRÙNG TƯƠNG TÁC =====")

print("Trùng Train - Validation:", trung_train_val)
print("Trùng Train - Test:", trung_train_test)
print("Trùng Validation - Test:", trung_val_test)

# 3. Kiểm tra mất hoặc thừa tương tác
id_sau_chia = id_train | id_val | id_test

print("\n===== KIỂM TRA TOÀN VẸN =====")

print("Mã đánh giá nguồn:", len(id_goc))
print("Mã đánh giá sau chia:", len(id_sau_chia))
print("Tương tác bị thiếu:", len(id_goc - id_sau_chia))
print("Tương tác thừa:", len(id_sau_chia - id_goc))

# 4. Kiểm tra thời gian giữa các tập
print("\n===== KIỂM TRA THỜI GIAN =====")

print(
    "Ngày cuối Train:",
    train["ngay_danh_gia"].max()
)

print(
    "Ngày đầu Validation:",
    validation["ngay_danh_gia"].min()
)

print(
    "Ngày cuối Validation:",
    validation["ngay_danh_gia"].max()
)

print(
    "Ngày đầu Test:",
    test["ngay_danh_gia"].min()
)

# 5. Kiểm tra bắt buộc
assert trung_train_val == 0
assert trung_train_test == 0
assert trung_val_test == 0

assert id_goc == id_sau_chia

assert (
    train["ngay_danh_gia"].max()
    < validation["ngay_danh_gia"].min()
)

assert (
    validation["ngay_danh_gia"].max()
    < test["ngay_danh_gia"].min()
)

assert len(train) == 835606
assert len(validation) == 179059
assert len(test) == 179059

print("\n===== KẾT QUẢ KIỂM TOÁN =====")
print("Không trùng tương tác: ĐẠT")
print("Không mất tương tác: ĐẠT")
print("Không chồng lấn thời gian: ĐẠT")
print("Quy mô ba tập: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 35
# ==================================================
# KIỂM TOÁN BƯỚC 6.3 – BA FILE TRAIN/VAL/TEST
# CHỈ ĐỌC – KHÔNG GHI ĐÈ DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cac_tap = {
    "train": (train, 835606),
    "validation": (validation, 179059),
    "test": (test, 179059)
}

du_lieu_file = {}

print("===== KIỂM TRA BA FILE ĐÃ LƯU =====")

for ten, (df_goc, so_dong) in cac_tap.items():

    duong_dan = THU_MUC / f"{ten}.csv"

    assert duong_dan.exists(), (
        f"Không tìm thấy file: {duong_dan}"
    )

    # Đọc file đã lưu
    df_file = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    # Tạo bản sao, không thay đổi dữ liệu gốc
    df_moi = df_goc.copy()

    # Kiểm tra cấu trúc
    assert df_file.shape == (so_dong, 10)
    assert df_moi.shape == (so_dong, 10)

    assert set(df_file.columns) == set(df_moi.columns)

    # Chuẩn hóa kiểu thời gian
    for df in [df_file, df_moi]:

        for cot in ["ngay_danh_gia", "ngay_dang"]:
            df[cot] = pd.to_datetime(
                df[cot],
                errors="raise",
                utc=True
            )

        assert df["ma_danh_gia"].is_unique
        assert df["ma_danh_gia"].notna().all()

    # Sắp xếp cùng thứ tự
    df_file = (
        df_file
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    df_moi = (
        df_moi
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    df_file = df_file[df_moi.columns]

    # So sánh toàn bộ 10 cột
    pd.testing.assert_frame_equal(
        df_file,
        df_moi,
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-10
    )

    du_lieu_file[ten] = df_file

    print(f"\n{ten}.csv")
    print("Số tương tác:", len(df_file))
    print("Số cột:", df_file.shape[1])
    print("Mã đánh giá trùng:", 0)
    print("Toàn bộ 10 cột: KHỚP")


# ==================================================
# KIỂM TRA TOÀN VẸN GIỮA BA FILE
# ==================================================

id_train = set(
    du_lieu_file["train"]["ma_danh_gia"]
)

id_val = set(
    du_lieu_file["validation"]["ma_danh_gia"]
)

id_test = set(
    du_lieu_file["test"]["ma_danh_gia"]
)

id_nguon = set(
    tuong_tac_theo_thoi_gian["ma_danh_gia"]
)

assert id_train.isdisjoint(id_val)
assert id_train.isdisjoint(id_test)
assert id_val.isdisjoint(id_test)

assert id_train | id_val | id_test == id_nguon

assert (
    du_lieu_file["train"]["ngay_danh_gia"].max()
    < du_lieu_file["validation"]["ngay_danh_gia"].min()
)

assert (
    du_lieu_file["validation"]["ngay_danh_gia"].max()
    < du_lieu_file["test"]["ngay_danh_gia"].min()
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 6.3 =====")
print("Ba file khớp dữ liệu trong bộ nhớ: ĐẠT")
print("Không trùng tương tác: ĐẠT")
print("Không mất tương tác: ĐẠT")
print("Không chồng lấn thời gian: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 36

# ==================================================
# BƯỚC 6.3 – KIỂM TRA VÀ LƯU TRAIN/VALIDATION/TEST
# KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI
# ==================================================

import pandas as pd
from pathlib import Path

thu_muc_luu = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

thu_muc_luu.mkdir(parents=True, exist_ok=True)

# 1. Các tập dữ liệu và số dòng yêu cầu
cac_tap = {
    "train": (train, 835606),
    "validation": (validation, 179059),
    "test": (test, 179059)
}

# 2. Kiểm tra trước khi lưu
assert sum(len(df) for df, _ in cac_tap.values()) == 1193724

assert (
    train["ngay_danh_gia"].max()
    < validation["ngay_danh_gia"].min()
)

assert (
    validation["ngay_danh_gia"].max()
    < test["ngay_danh_gia"].min()
)

# Kiểm tra không trùng mã đánh giá
id_train = set(train["ma_danh_gia"])
id_val = set(validation["ma_danh_gia"])
id_test = set(test["ma_danh_gia"])

assert id_train.isdisjoint(id_val)
assert id_train.isdisjoint(id_test)
assert id_val.isdisjoint(id_test)

print("===== KIỂM TRA VÀ LƯU BA TẬP =====")

# 3. Kiểm tra hoặc tạo từng file
for ten, (df_nguon, so_dong) in cac_tap.items():

    duong_dan = thu_muc_luu / f"{ten}.csv"

    assert df_nguon.shape == (so_dong, 10)
    assert df_nguon["ma_danh_gia"].is_unique

    if duong_dan.exists():

        print(f"\n{ten}.csv đã tồn tại. Không ghi đè.")

    else:

        df_nguon.to_csv(
            duong_dan,
            index=False,
            encoding="utf-8-sig",
            mode="x"
        )

        print(f"\nĐã tạo {ten}.csv")

    # 4. Đọc lại dữ liệu
    kiem_tra = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    df_moi = df_nguon.copy()

    assert kiem_tra.shape == (so_dong, 10)
    assert set(kiem_tra.columns) == set(df_moi.columns)

    # 5. Chuẩn hóa thời gian
    for df in [kiem_tra, df_moi]:

        for cot in ["ngay_danh_gia", "ngay_dang"]:

            df[cot] = pd.to_datetime(
                df[cot],
                errors="raise",
                utc=True
            )

            assert df[cot].notna().all()

        assert df["ma_danh_gia"].is_unique

    # 6. Sắp xếp cùng thứ tự
    kiem_tra = (
        kiem_tra
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    df_moi = (
        df_moi
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    # Chuẩn hóa thứ tự cột
    kiem_tra = kiem_tra[df_moi.columns]

    # 7. So sánh toàn bộ dữ liệu
    pd.testing.assert_frame_equal(
        kiem_tra,
        df_moi,
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-10
    )

    print("Số tương tác:", len(kiem_tra))
    print("Số cột:", kiem_tra.shape[1])
    print("Mã đánh giá trùng:", 0)
    print("Toàn bộ 10 cột: KHỚP")


# 8. Hoàn tất
print("\n===== HOÀN THÀNH BƯỚC 6 =====")
print("Thư mục:", thu_muc_luu)
print("Tổng tương tác:", 1193724)
print("Ba tập dữ liệu: ĐẠT")
print("Không chồng lấn thời gian: ĐẠT")
print("Không trùng tương tác: ĐẠT")
print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")


#### CELL 38
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 7.1 – KIỂM TRA LỊCH SỬ NGƯỜI DÙNG
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

train = pd.read_csv(thu_muc / "train.csv", low_memory=False)
validation = pd.read_csv(thu_muc / "validation.csv", low_memory=False)
test = pd.read_csv(thu_muc / "test.csv", low_memory=False)

# 1. Tập người dùng từng xuất hiện
nguoi_dung_train = set(train["ma_nguoi_dung"])
nguoi_dung_validation = set(validation["ma_nguoi_dung"])
nguoi_dung_test = set(test["ma_nguoi_dung"])

# 2. Lịch sử trước Validation: chỉ Train
nguoi_dung_co_lich_su_val = (
    nguoi_dung_validation & nguoi_dung_train
)

# 3. Lịch sử trước Test: Train + Validation
nguoi_dung_lich_su_test = (
    nguoi_dung_train | nguoi_dung_validation
)

nguoi_dung_co_lich_su_test = (
    nguoi_dung_test & nguoi_dung_lich_su_test
)

# 4. Kiểm tra lịch sử tích cực
nguoi_dung_thich_train = set(
    train.loc[
        train["thich"] == 1, "ma_nguoi_dung"
    ]
)

du_lieu_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

nguoi_dung_thich_truoc_test = set(
    du_lieu_truoc_test.loc[
        du_lieu_truoc_test["thich"] == 1,
        "ma_nguoi_dung"
    ]
)

# 5. Thống kê
print("===== LỊCH SỬ NGƯỜI DÙNG VALIDATION =====")

print("Tổng người dùng Validation:", len(nguoi_dung_validation))
print("Có lịch sử trong Train:", len(nguoi_dung_co_lich_su_val))
print(
    "Chưa có lịch sử:",
    len(nguoi_dung_validation - nguoi_dung_train)
)
print(
    "Có lịch sử tích cực:",
    len(nguoi_dung_validation & nguoi_dung_thich_train)
)

print("\n===== LỊCH SỬ NGƯỜI DÙNG TEST =====")

print("Tổng người dùng Test:", len(nguoi_dung_test))
print(
    "Có lịch sử trước Test:",
    len(nguoi_dung_co_lich_su_test)
)
print(
    "Chưa có lịch sử:",
    len(nguoi_dung_test - nguoi_dung_lich_su_test)
)
print(
    "Có lịch sử tích cực:",
    len(nguoi_dung_test & nguoi_dung_thich_truoc_test)
)


#### CELL 42

# ==================================================
# KIỂM TOÁN BƯỚC 7.1 – LỊCH SỬ VÀ COLD-START
# CHỈ ĐỌC – KHÔNG THAY ĐỔI HOẶC LƯU DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cot_can_doc = [
    "ma_danh_gia",
    "ma_nguoi_dung",
    "ngay_danh_gia",
    "thich"
]

# 1. Đọc dữ liệu
train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot_can_doc
)

val_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_can_doc
)

test_kt = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=cot_can_doc
)

# 2. Chuẩn hóa thời gian
for df in [train_kt, val_kt, test_kt]:
    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        errors="raise",
        utc=True
    )

# 3. Kiểm tra thứ tự thời gian
assert (
    train_kt["ngay_danh_gia"].max()
    < val_kt["ngay_danh_gia"].min()
)

assert (
    val_kt["ngay_danh_gia"].max()
    < test_kt["ngay_danh_gia"].min()
)

# 4. Tập người dùng từng giai đoạn
u_train = set(train_kt["ma_nguoi_dung"])
u_val = set(val_kt["ma_nguoi_dung"])
u_test = set(test_kt["ma_nguoi_dung"])

# 5. Người dùng có lịch sử trước Validation
val_co_lich_su = u_val & u_train
val_cold_start = u_val - u_train

# 6. Người dùng có lịch sử trước Test
u_truoc_test = u_train | u_val

test_co_lich_su = u_test & u_truoc_test
test_cold_start = u_test - u_truoc_test

# 7. Người dùng có đánh giá tích cực trong lịch sử
u_thich_train = set(
    train_kt.loc[
        train_kt["thich"] == 1,
        "ma_nguoi_dung"
    ]
)

u_thich_val = set(
    val_kt.loc[
        val_kt["thich"] == 1,
        "ma_nguoi_dung"
    ]
)

u_thich_truoc_test = u_thich_train | u_thich_val

val_co_thich = u_val & u_thich_train
test_co_thich = u_test & u_thich_truoc_test

# 8. In kết quả Validation
print("===== KIỂM TOÁN VALIDATION =====")

print("Tổng người dùng:", len(u_val))
print("Có lịch sử Train:", len(val_co_lich_su))
print("Cold-start:", len(val_cold_start))
print("Có lịch sử tích cực:", len(val_co_thich))

print(
    "Có lịch sử nhưng chưa có lượt thích:",
    len(val_co_lich_su - val_co_thich)
)

print(
    "Tỷ lệ cold-start:",
    f"{len(val_cold_start) / len(u_val):.2%}"
)

# 9. In kết quả Test
print("\n===== KIỂM TOÁN TEST =====")

print("Tổng người dùng:", len(u_test))
print("Có lịch sử Train + Validation:",
      len(test_co_lich_su))

print("Cold-start:", len(test_cold_start))
print("Có lịch sử tích cực:", len(test_co_thich))

print(
    "Có lịch sử nhưng chưa có lượt thích:",
    len(test_co_lich_su - test_co_thich)
)

print(
    "Tỷ lệ cold-start:",
    f"{len(test_cold_start) / len(u_test):.2%}"
)

# 10. Kiểm tra tính đầy đủ của phân loại
assert len(val_co_lich_su) + len(val_cold_start) == len(u_val)

assert len(test_co_lich_su) + len(test_cold_start) == len(u_test)

assert val_co_thich.issubset(val_co_lich_su)
assert test_co_thich.issubset(test_co_lich_su)

print("\n===== KIỂM TRA TOÀN VẸN =====")
print("Phân loại người dùng đầy đủ: ĐẠT")
print("Nguồn lịch sử đúng thứ tự thời gian: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 43
import pandas as pd

# ==========================================
# BƯỚC 7.2 – XÂY DỰNG LỊCH SỬ NGƯỜI DÙNG
# ==========================================

def tao_lich_su_nguoi_dung(du_lieu):

    # Sắp xếp để lịch sử có thứ tự thời gian
    du_lieu = du_lieu.sort_values(
        ["ngay_danh_gia", "ma_danh_gia"]
    ).copy()

    # Danh sách công thức đã tương tác
    lich_su_tuong_tac = (
        du_lieu.groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(list)
        .rename("cong_thuc_da_tuong_tac")
    )

    # Danh sách công thức được đánh giá tích cực
    lich_su_thich = (
        du_lieu.loc[du_lieu["thich"] == 1]
        .groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(list)
        .rename("cong_thuc_da_thich")
    )

    # Ghép hai loại lịch sử
    lich_su = pd.concat(
        [lich_su_tuong_tac, lich_su_thich],
        axis=1
    ).reset_index()

    # Người dùng chưa có đánh giá tích cực
    lich_su["cong_thuc_da_thich"] = (
        lich_su["cong_thuc_da_thich"]
        .apply(lambda x: x if isinstance(x, list) else [])
    )

    # Đếm số tương tác và số lượt thích
    lich_su["so_tuong_tac"] = (
        lich_su["cong_thuc_da_tuong_tac"].apply(len)
    )

    lich_su["so_luot_thich"] = (
        lich_su["cong_thuc_da_thich"].apply(len)
    )

    return lich_su


# Lịch sử phục vụ Validation
lich_su_validation = tao_lich_su_nguoi_dung(
    train
)

# Lịch sử phục vụ Test
du_lieu_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

lich_su_test = tao_lich_su_nguoi_dung(
    du_lieu_truoc_test
)

# ==========================================
# KIỂM TRA KẾT QUẢ
# ==========================================

print("===== LỊCH SỬ VALIDATION =====")
print("Số người dùng:", len(lich_su_validation))
print(
    "Có lịch sử tích cực:",
    (lich_su_validation["so_luot_thich"] > 0).sum()
)

print("\n===== LỊCH SỬ TEST =====")
print("Số người dùng:", len(lich_su_test))
print(
    "Có lịch sử tích cực:",
    (lich_su_test["so_luot_thich"] > 0).sum()
)

print("\n===== VÍ DỤ LỊCH SỬ VALIDATION =====")
display(lich_su_validation.head(5))

print("\n===== VÍ DỤ LỊCH SỬ TEST =====")
display(lich_su_test.head(5))


#### CELL 44

# ==================================================
# KIỂM TOÁN BƯỚC 7.2 – NỘI DUNG LỊCH SỬ
# CHỈ KIỂM TRA – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd

# 1. Xác định mốc bắt đầu Validation và Test
moc_val = pd.to_datetime(
    validation["ngay_danh_gia"], utc=True
).min()

moc_test = pd.to_datetime(
    test["ngay_danh_gia"], utc=True
).min()


# 2. Hàm kiểm toán lịch sử
def kiem_toan_lich_su(nguon, lich_su, moc, ten):

    du_lieu = nguon[
        [
            "ma_danh_gia",
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "ngay_danh_gia",
            "thich"
        ]
    ].copy()

    du_lieu["ngay_danh_gia"] = pd.to_datetime(
        du_lieu["ngay_danh_gia"],
        errors="raise",
        utc=True
    )

    # Không sử dụng tương tác tương lai
    assert (
        du_lieu["ngay_danh_gia"] < moc
    ).all()

    # Sắp xếp theo đúng quy tắc trong Bước 7.2
    du_lieu = du_lieu.sort_values(
        ["ngay_danh_gia", "ma_danh_gia"]
    )

    # Tạo lại danh sách từ dữ liệu nguồn
    tt_ky_vong = (
        du_lieu
        .groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(list)
        .to_dict()
    )

    thich_ky_vong = (
        du_lieu.loc[du_lieu["thich"] == 1]
        .groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(list)
        .to_dict()
    )

    # Kiểm tra tập người dùng
    assert lich_su["ma_nguoi_dung"].is_unique

    assert set(lich_su["ma_nguoi_dung"]) == set(
        tt_ky_vong
    )

    # Đối chiếu danh sách của từng người dùng
    sai_tuong_tac = 0
    sai_thich = 0
    sai_so_luong = 0

    for dong in lich_su.itertuples(index=False):

        uid = dong.ma_nguoi_dung

        ds_tt = tt_ky_vong[uid]
        ds_thich = thich_ky_vong.get(uid, [])

        if dong.cong_thuc_da_tuong_tac != ds_tt:
            sai_tuong_tac += 1

        if dong.cong_thuc_da_thich != ds_thich:
            sai_thich += 1

        if (
            dong.so_tuong_tac != len(ds_tt)
            or dong.so_luot_thich != len(ds_thich)
        ):
            sai_so_luong += 1

    print(f"\n===== KIỂM TOÁN {ten} =====")

    print("Tổng tương tác nguồn:", len(du_lieu))
    print("Số người dùng trong lịch sử:", len(lich_su))
    print(
        "Người dùng có lịch sử tích cực:",
        (lich_su["so_luot_thich"] > 0).sum()
    )

    print("Sai danh sách tương tác:", sai_tuong_tac)
    print("Sai danh sách đã thích:", sai_thich)
    print("Sai số lượng tương tác/thích:", sai_so_luong)

    assert sai_tuong_tac == 0
    assert sai_thich == 0
    assert sai_so_luong == 0

    print("Lịch sử được tạo từ dữ liệu quá khứ: ĐẠT")
    print("Nội dung lịch sử: KHỚP")


# 3. Kiểm toán lịch sử Validation
kiem_toan_lich_su(
    train,
    lich_su_validation,
    moc_val,
    "VALIDATION"
)

# 4. Kiểm toán lịch sử Test
du_lieu_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

kiem_toan_lich_su(
    du_lieu_truoc_test,
    lich_su_test,
    moc_test,
    "TEST"
)

print("\n===== KẾT QUẢ BƯỚC 7.2 =====")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 46
# ==================================================
# KIỂM TOÁN BƯỚC 7.3 – HAI FILE LỊCH SỬ
# CHỈ ĐỌC – KHÔNG GHI ĐÈ DỮ LIỆU
# ==================================================

import pandas as pd
import json
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cac_lich_su = {
    "lich_su_validation": (
        lich_su_validation, 108559, 835606, 96741
    ),
    "lich_su_test": (
        lich_su_test, 142118, 1014665, 122437
    )
}

cot_danh_sach = [
    "cong_thuc_da_tuong_tac",
    "cong_thuc_da_thich"
]

print("===== KIỂM TOÁN FILE LỊCH SỬ =====")

for ten, (df_goc, so_nguoi, so_tt, so_nguoi_thich) in cac_lich_su.items():

    duong_dan = THU_MUC / f"{ten}.csv"

    assert duong_dan.exists(), (
        f"Không tìm thấy file: {duong_dan}"
    )

    # 1. Đọc file đã lưu
    df_file = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    # 2. Tạo bản sao dữ liệu trong bộ nhớ
    df_moi = df_goc.copy()

    # 3. Kiểm tra cấu trúc
    assert df_file.shape == (so_nguoi, 5)
    assert df_moi.shape == (so_nguoi, 5)

    assert set(df_file.columns) == set(df_moi.columns)

    # 4. Chuyển chuỗi JSON về danh sách Python
    for cot in cot_danh_sach:
        df_file[cot] = df_file[cot].apply(json.loads)

        assert df_file[cot].apply(
            lambda x: isinstance(x, list)
        ).all()

    # 5. Kiểm tra mã người dùng
    assert df_file["ma_nguoi_dung"].is_unique
    assert df_file["ma_nguoi_dung"].notna().all()

    # 6. Sắp xếp cùng thứ tự
    df_file = (
        df_file
        .sort_values("ma_nguoi_dung")
        .reset_index(drop=True)
    )

    df_moi = (
        df_moi
        .sort_values("ma_nguoi_dung")
        .reset_index(drop=True)
    )

    df_file = df_file[df_moi.columns]

    # 7. So sánh toàn bộ 5 cột
    pd.testing.assert_frame_equal(
        df_file,
        df_moi,
        check_dtype=False
    )

    # 8. Kiểm tra số lượng tương tác
    assert df_file["so_tuong_tac"].sum() == so_tt

    assert (
        df_file["so_tuong_tac"]
        == df_file["cong_thuc_da_tuong_tac"].apply(len)
    ).all()

    assert (
        df_file["so_luot_thich"]
        == df_file["cong_thuc_da_thich"].apply(len)
    ).all()

    assert (
        df_file["so_luot_thich"]
        <= df_file["so_tuong_tac"]
    ).all()

    # 9. Kiểm tra số người dùng có lịch sử tích cực
    assert (
        df_file["so_luot_thich"] > 0
    ).sum() == so_nguoi_thich

    print(f"\n===== {ten.upper()} =====")
    print("Số người dùng:", len(df_file))
    print("Tổng tương tác:", df_file["so_tuong_tac"].sum())

    print(
        "Người dùng có lịch sử tích cực:",
        (df_file["so_luot_thich"] > 0).sum()
    )

    print(
        "Mã người dùng trùng:",
        df_file["ma_nguoi_dung"].duplicated().sum()
    )

    print("Hai danh sách công thức: KHỚP")
    print("Toàn bộ 5 cột dữ liệu: KHỚP")

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 7.3 =====")
print("Hai file lịch sử: ĐẠT")
print("Không phát hiện sai lệch dữ liệu")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 47

# ==================================================
# BƯỚC 7.3 – KIỂM TRA VÀ LƯU LỊCH SỬ NGƯỜI DÙNG
# KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI
# ==================================================

import pandas as pd
import json
from pathlib import Path

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

thu_muc.mkdir(parents=True, exist_ok=True)

cac_lich_su = {
    "lich_su_validation": (
        lich_su_validation, 108559, 835606, 96741
    ),
    "lich_su_test": (
        lich_su_test, 142118, 1014665, 122437
    )
}

cot_danh_sach = [
    "cong_thuc_da_tuong_tac",
    "cong_thuc_da_thich"
]

print("===== KIỂM TRA VÀ LƯU LỊCH SỬ =====")

for ten, (df_nguon, so_nguoi, so_tt, so_thich) in cac_lich_su.items():

    duong_dan = thu_muc / f"{ten}.csv"

    # 1. Kiểm tra dữ liệu trong bộ nhớ
    assert df_nguon.shape == (so_nguoi, 5)
    assert df_nguon["ma_nguoi_dung"].is_unique
    assert df_nguon["ma_nguoi_dung"].notna().all()

    assert df_nguon["so_tuong_tac"].sum() == so_tt
    assert (df_nguon["so_luot_thich"] > 0).sum() == so_thich

    assert (
        df_nguon["so_tuong_tac"]
        == df_nguon["cong_thuc_da_tuong_tac"].apply(len)
    ).all()

    assert (
        df_nguon["so_luot_thich"]
        == df_nguon["cong_thuc_da_thich"].apply(len)
    ).all()

    assert (
        df_nguon["so_luot_thich"]
        <= df_nguon["so_tuong_tac"]
    ).all()

    # 2. Chuẩn bị dữ liệu lưu dưới dạng JSON
    du_lieu_luu = df_nguon.copy()

    for cot in cot_danh_sach:
        du_lieu_luu[cot] = du_lieu_luu[cot].apply(
            lambda ds: json.dumps(
                [int(ma) for ma in ds],
                ensure_ascii=False
            )
        )

    # 3. Chỉ tạo file khi chưa tồn tại
    if duong_dan.exists():
        print(f"\n{ten}.csv đã tồn tại. Không ghi đè.")
    else:
        du_lieu_luu.to_csv(
            duong_dan,
            index=False,
            encoding="utf-8-sig",
            mode="x"
        )
        print(f"\nĐã tạo {ten}.csv")

    # 4. Đọc lại file
    kiem_tra = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    assert kiem_tra.shape == (so_nguoi, 5)
    assert set(kiem_tra.columns) == set(df_nguon.columns)

    # 5. Khôi phục danh sách từ JSON
    for cot in cot_danh_sach:
        kiem_tra[cot] = kiem_tra[cot].apply(json.loads)

        assert kiem_tra[cot].apply(
            lambda ds: isinstance(ds, list)
        ).all()

    # 6. Chuẩn hóa thứ tự bản ghi và cột
    kiem_tra = (
        kiem_tra
        .sort_values("ma_nguoi_dung")
        .reset_index(drop=True)
    )

    du_lieu_moi = (
        df_nguon
        .sort_values("ma_nguoi_dung")
        .reset_index(drop=True)
    )

    kiem_tra = kiem_tra[du_lieu_moi.columns]

    # 7. Đối chiếu toàn bộ 5 cột
    pd.testing.assert_frame_equal(
        kiem_tra,
        du_lieu_moi,
        check_dtype=False
    )

    print("Số người dùng:", len(kiem_tra))
    print("Tổng tương tác:", kiem_tra["so_tuong_tac"].sum())

    print(
        "Người dùng có lịch sử tích cực:",
        (kiem_tra["so_luot_thich"] > 0).sum()
    )

    print(
        "Mã người dùng trùng:",
        kiem_tra["ma_nguoi_dung"].duplicated().sum()
    )

    print("Hai danh sách công thức: KHỚP")
    print("Toàn bộ 5 cột: KHỚP")


print("\n===== HOÀN THÀNH BƯỚC 7 =====")
print("Hai file lịch sử: ĐẠT")
print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")


#### CELL 50
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 8.1 – KHẢO SÁT CỬA SỔ ĐÁNH GIÁ
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu
train = pd.read_csv(thu_muc / "train.csv", low_memory=False)
validation = pd.read_csv(thu_muc / "validation.csv", low_memory=False)
test = pd.read_csv(thu_muc / "test.csv", low_memory=False)

# 2. Chuẩn hóa ngày đánh giá
for df in [train, validation, test]:
    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        errors="coerce",
        utc=True
    )
    assert df["ngay_danh_gia"].notna().all()

# 3. Xác định mốc bắt đầu
moc_val = validation["ngay_danh_gia"].min()
moc_test = test["ngay_danh_gia"].min()

# 4. Người dùng có lịch sử tích cực trước Validation
nguoi_dung_thich_train = set(
    train.loc[
        train["thich"] == 1, "ma_nguoi_dung"
    ]
)

# 5. Người dùng có lịch sử tích cực trước Test
du_lieu_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

nguoi_dung_thich_truoc_test = set(
    du_lieu_truoc_test.loc[
        du_lieu_truoc_test["thich"] == 1,
        "ma_nguoi_dung"
    ]
)

# 6. Khảo sát các cửa sổ
ket_qua = []

for ten, df, moc, nguoi_dung_co_lich_su in [
    ("Validation", validation, moc_val, nguoi_dung_thich_train),
    ("Test", test, moc_test, nguoi_dung_thich_truoc_test)
]:

    for so_ngay in [30, 90, 180]:

        ngay_ket_thuc = moc + pd.to_timedelta(
            int(so_ngay),
            unit="D"
        )

        du_lieu_cua_so = df.loc[
            (df["ngay_danh_gia"] >= moc)
            & (df["ngay_danh_gia"] < ngay_ket_thuc)
        ]

        tuong_tac_tich_cuc = du_lieu_cua_so.loc[
            du_lieu_cua_so["thich"] == 1
        ]

        nguoi_dung_du_dieu_kien = (
            set(tuong_tac_tich_cuc["ma_nguoi_dung"])
            & nguoi_dung_co_lich_su
        )

        ket_qua.append({
            "tap_du_lieu": ten,
            "cua_so_ngay": so_ngay,
            "so_tuong_tac": len(du_lieu_cua_so),
            "so_tuong_tac_tich_cuc": len(tuong_tac_tich_cuc),
            "so_nguoi_dung_du_dieu_kien": len(
                nguoi_dung_du_dieu_kien
            )
        })

# 7. Hiển thị kết quả
bang_khao_sat = pd.DataFrame(ket_qua)

print("===== KHẢO SÁT CỬA SỔ ĐÁNH GIÁ =====")
print(bang_khao_sat.to_string(index=False))

print("\n===== MỐC BẮT ĐẦU =====")
print("Validation:", moc_val)
print("Test:", moc_test)


#### CELL 51
# ==================================================
# KIỂM TOÁN BƯỚC 8.1 – CỬA SỔ ĐÁNH GIÁ 180 NGÀY
# CHỈ ĐỌC – KHÔNG THAY ĐỔI HOẶC LƯU DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu để kiểm toán
cot_can_doc = [
    "ma_danh_gia",
    "ma_nguoi_dung",
    "ngay_danh_gia",
    "thich"
]

validation_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_can_doc
)

test_kt = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=cot_can_doc
)

# 2. Chuẩn hóa thời gian
for df in [validation_kt, test_kt]:

    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        errors="raise",
        utc=True
    )

    assert df["ngay_danh_gia"].notna().all()
    assert df["ma_danh_gia"].is_unique

# 3. Thời lượng cửa sổ
so_ngay = 180

khoang_thoi_gian = pd.to_timedelta(
    so_ngay,
    unit="D"
)

# 4. Hàm kiểm toán từng tập
def kiem_toan_cua_so(df, ten, so_tt_ky_vong,
                     so_tich_cuc_ky_vong):

    # Mốc bắt đầu từ tập gốc chưa lọc người dùng
    moc_bat_dau = df["ngay_danh_gia"].min()

    moc_ket_thuc = (
        moc_bat_dau + khoang_thoi_gian
    )

    # Chọn các tương tác trong 180 ngày
    dieu_kien = (
        df["ngay_danh_gia"].ge(moc_bat_dau)
        & df["ngay_danh_gia"].lt(moc_ket_thuc)
    )

    cua_so = df.loc[dieu_kien].copy()

    so_tuong_tac = len(cua_so)

    so_tich_cuc = (
        cua_so["thich"] == 1
    ).sum()

    so_khong_tich_cuc = (
        cua_so["thich"] == 0
    ).sum()

    so_chua_xac_dinh = (
        cua_so["thich"].isna()
    ).sum()

    # 5. Kiểm tra kết quả
    assert so_tuong_tac == so_tt_ky_vong
    assert so_tich_cuc == so_tich_cuc_ky_vong

    assert (
        so_tich_cuc
        + so_khong_tich_cuc
        + so_chua_xac_dinh
    ) == so_tuong_tac

    assert (
        cua_so["ngay_danh_gia"] >= moc_bat_dau
    ).all()

    assert (
        cua_so["ngay_danh_gia"] < moc_ket_thuc
    ).all()

    assert (
        len(df) == so_tuong_tac
        + (~dieu_kien).sum()
    )

    print(f"\n===== {ten.upper()} =====")

    print("Tổng tương tác tập gốc:", len(df))
    print("Bắt đầu:", moc_bat_dau)
    print("Kết thúc (không bao gồm):", moc_ket_thuc)

    print("Tương tác trong 180 ngày:", so_tuong_tac)
    print("Tương tác tích cực:", so_tich_cuc)
    print("Tương tác không tích cực:",
          so_khong_tich_cuc)
    print("Tương tác chưa xác định:",
          so_chua_xac_dinh)

    print("Ngoài cửa sổ:", (~dieu_kien).sum())
    print("Kiểm tra ranh giới thời gian: ĐẠT")

# 6. Kiểm toán Validation
kiem_toan_cua_so(
    validation_kt,
    "Validation",
    38295,
    33004
)

# 7. Kiểm toán Test
kiem_toan_cua_so(
    test_kt,
    "Test",
    25155,
    21709
)

print("\n===== KẾT QUẢ KIỂM TOÁN 8.1 =====")
print("Cửa sổ 180 ngày: ĐẠT")
print("Không có tương tác ngoài cửa sổ")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 53
import pandas as pd

# ==========================================
# BƯỚC 8.2 – XÁC ĐỊNH CỬA SỔ 180 NGÀY
# ==========================================

so_ngay_danh_gia = 180

# 1. Xác định thời điểm bắt đầu
moc_val = validation["ngay_danh_gia"].min()
moc_test = test["ngay_danh_gia"].min()

# 2. Xác định thời điểm kết thúc
# Sử dụng unit="D" để tránh cảnh báo NumPy
khoang_thoi_gian = pd.to_timedelta(
    so_ngay_danh_gia,
    unit="D"
)

ket_thuc_val = moc_val + khoang_thoi_gian
ket_thuc_test = moc_test + khoang_thoi_gian

# 3. Lấy tương tác trong cửa sổ
danh_gia_validation = validation.loc[
    (validation["ngay_danh_gia"] >= moc_val)
    & (validation["ngay_danh_gia"] < ket_thuc_val)
].copy()

danh_gia_test = test.loc[
    (test["ngay_danh_gia"] >= moc_test)
    & (test["ngay_danh_gia"] < ket_thuc_test)
].copy()

# 4. Người dùng có lịch sử tích cực trước Validation
nguoi_dung_thich_train = set(
    train.loc[
        train["thich"] == 1,
        "ma_nguoi_dung"
    ]
)

# 5. Người dùng có lịch sử tích cực trước Test
du_lieu_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

nguoi_dung_thich_truoc_test = set(
    du_lieu_truoc_test.loc[
        du_lieu_truoc_test["thich"] == 1,
        "ma_nguoi_dung"
    ]
)

# 6. Xác định người dùng đủ điều kiện sơ bộ
nguoi_dung_val = (
    set(
        danh_gia_validation.loc[
            danh_gia_validation["thich"] == 1,
            "ma_nguoi_dung"
        ]
    )
    & nguoi_dung_thich_train
)

nguoi_dung_test = (
    set(
        danh_gia_test.loc[
            danh_gia_test["thich"] == 1,
            "ma_nguoi_dung"
        ]
    )
    & nguoi_dung_thich_truoc_test
)

# 7. Chỉ giữ tương tác của người dùng đủ điều kiện
danh_gia_validation = danh_gia_validation.loc[
    danh_gia_validation["ma_nguoi_dung"].isin(
        nguoi_dung_val
    )
].copy()

danh_gia_test = danh_gia_test.loc[
    danh_gia_test["ma_nguoi_dung"].isin(
        nguoi_dung_test
    )
].copy()

# 8. Kiểm tra
assert len(nguoi_dung_val) == 6725
assert len(nguoi_dung_test) == 3186

assert danh_gia_validation["ngay_danh_gia"].max() < ket_thuc_val
assert danh_gia_test["ngay_danh_gia"].max() < ket_thuc_test

print("===== CỬA SỔ ĐÁNH GIÁ 180 NGÀY =====")

print("\nValidation")
print("Bắt đầu:", moc_val)
print("Kết thúc (không bao gồm):", ket_thuc_val)
print("Người dùng đủ điều kiện:", len(nguoi_dung_val))
print("Tương tác của người dùng đủ điều kiện:",
      len(danh_gia_validation))
print("Tương tác tích cực:",
      (danh_gia_validation["thich"] == 1).sum())

print("\nTest")
print("Bắt đầu:", moc_test)
print("Kết thúc (không bao gồm):", ket_thuc_test)
print("Người dùng đủ điều kiện:", len(nguoi_dung_test))
print("Tương tác của người dùng đủ điều kiện:",
      len(danh_gia_test))
print("Tương tác tích cực:",
      (danh_gia_test["thich"] == 1).sum())


#### CELL 54

# ==================================================
# KIỂM TOÁN BƯỚC 8.2 – ĐIỀU KIỆN CHỌN NGƯỜI DÙNG
# CHỈ ĐỌC – KHÔNG LƯU HOẶC GHI ĐÈ FILE
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu cần thiết
cot = [
    "ma_nguoi_dung",
    "ngay_danh_gia",
    "thich"
]

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot
)

val_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot
)

test_kt = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=cot
)

# 2. Chuẩn hóa ngày tháng
for df in [train_kt, val_kt, test_kt]:
    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        errors="raise",
        utc=True
    )

# 3. Xác định mốc và cửa sổ
moc_val_kt = val_kt["ngay_danh_gia"].min()
moc_test_kt = test_kt["ngay_danh_gia"].min()

khoang = pd.to_timedelta(180, unit="D")

# 4. Hàm kiểm toán
def kiem_toan_nguoi_dung(
    df,
    lich_su,
    moc,
    ten,
    so_nguoi_ky_vong,
    so_tt_ky_vong,
    so_thich_ky_vong
):

    # Kiểm tra dữ liệu lịch sử chỉ thuộc quá khứ
    assert (
        lich_su["ngay_danh_gia"].max() < moc
    )

    # Lấy tương tác thuộc cửa sổ 180 ngày
    cua_so = df.loc[
        (df["ngay_danh_gia"] >= moc)
        & (df["ngay_danh_gia"] < moc + khoang)
    ].copy()

    # Tất cả người dùng trong cửa sổ
    u_cua_so = set(cua_so["ma_nguoi_dung"])

    # Người dùng có lịch sử tích cực
    u_lich_su = set(
        lich_su.loc[
            lich_su["thich"] == 1,
            "ma_nguoi_dung"
        ]
    )

    # Người dùng có tương tác tích cực trong tương lai
    u_tuong_lai = set(
        cua_so.loc[
            cua_so["thich"] == 1,
            "ma_nguoi_dung"
        ]
    )

    # Người dùng đủ cả hai điều kiện
    u_du_dieu_kien = (
        u_lich_su & u_tuong_lai
    )

    # Phân loại không chồng lấn
    chi_co_lich_su = (
        (u_cua_so & u_lich_su) - u_tuong_lai
    )

    chi_co_tuong_lai = (
        u_tuong_lai - u_lich_su
    )

    khong_co_ca_hai = (
        u_cua_so - (u_lich_su | u_tuong_lai)
    )

    # Tương tác thuộc người dùng đủ điều kiện
    du_lieu_chon = cua_so.loc[
        cua_so["ma_nguoi_dung"].isin(
            u_du_dieu_kien
        )
    ]

    # Kiểm tra
    assert len(u_du_dieu_kien) == so_nguoi_ky_vong
    assert len(du_lieu_chon) == so_tt_ky_vong

    assert (
        du_lieu_chon["thich"] == 1
    ).sum() == so_thich_ky_vong

    assert (
        len(u_du_dieu_kien)
        + len(chi_co_lich_su)
        + len(chi_co_tuong_lai)
        + len(khong_co_ca_hai)
        == len(u_cua_so)
    )

    # Hiển thị
    print(f"\n===== KIỂM TOÁN {ten.upper()} =====")

    print("Người dùng trong 180 ngày:", len(u_cua_so))

    print(
        "Đủ cả hai điều kiện:",
        len(u_du_dieu_kien)
    )

    print(
        "Chỉ có lịch sử tích cực:",
        len(chi_co_lich_su)
    )

    print(
        "Chỉ có tương tác tích cực tương lai:",
        len(chi_co_tuong_lai)
    )

    print(
        "Không có cả hai điều kiện:",
        len(khong_co_ca_hai)
    )

    print(
        "Tỷ lệ người dùng được chọn:",
        f"{len(u_du_dieu_kien) / len(u_cua_so):.2%}"
    )

    print(
        "Số tương tác được chọn:",
        len(du_lieu_chon)
    )

    print(
        "Số tương tác tích cực được chọn:",
        (du_lieu_chon["thich"] == 1).sum()
    )

    print("Phân loại không trùng hoặc thiếu: ĐẠT")


# 5. Kiểm toán Validation
kiem_toan_nguoi_dung(
    val_kt,
    train_kt,
    moc_val_kt,
    "Validation",
    6725,
    29415,
    26846
)

# 6. Kiểm toán Test
lich_su_truoc_test_kt = pd.concat(
    [train_kt, val_kt],
    ignore_index=True
)

kiem_toan_nguoi_dung(
    test_kt,
    lich_su_truoc_test_kt,
    moc_test_kt,
    "Test",
    3186,
    16865,
    15851
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 8.2 =====")
print("Điều kiện lựa chọn người dùng: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 55

# ==================================================
# KIỂM TOÁN BƯỚC 8.3 – HAI FILE ĐÁNH GIÁ 180 NGÀY
# CHỈ ĐỌC – KHÔNG GHI ĐÈ DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cac_tap = {
    "Validation": {
        "du_lieu": danh_gia_validation,
        "tap_goc": validation,
        "file": "danh_gia_validation_180_ngay.csv",
        "so_tuong_tac": 29415,
        "so_nguoi_dung": 6725,
        "so_tich_cuc": 26846
    },
    "Test": {
        "du_lieu": danh_gia_test,
        "tap_goc": test,
        "file": "danh_gia_test_180_ngay.csv",
        "so_tuong_tac": 16865,
        "so_nguoi_dung": 3186,
        "so_tich_cuc": 15851
    }
}

print("===== KIỂM TOÁN FILE ĐÁNH GIÁ 180 NGÀY =====")

for ten, thong_tin in cac_tap.items():

    duong_dan = THU_MUC / thong_tin["file"]

    assert duong_dan.exists(), (
        f"Không tìm thấy file: {duong_dan}"
    )

    # 1. Đọc file và sao chép dữ liệu trong bộ nhớ
    df_file = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    df_moi = thong_tin["du_lieu"].copy()

    # 2. Kiểm tra cấu trúc
    assert df_file.shape == (
        thong_tin["so_tuong_tac"], 10
    )

    assert df_moi.shape == (
        thong_tin["so_tuong_tac"], 10
    )

    assert set(df_file.columns) == set(df_moi.columns)

    # 3. Chuẩn hóa thời gian
    for df in [df_file, df_moi]:

        for cot in ["ngay_danh_gia", "ngay_dang"]:
            df[cot] = pd.to_datetime(
                df[cot],
                errors="raise",
                utc=True
            )

            assert df[cot].notna().all()

        assert df["ma_danh_gia"].is_unique

    # 4. Xác định mốc 180 ngày từ tập gốc
    ngay_goc = pd.to_datetime(
        thong_tin["tap_goc"]["ngay_danh_gia"],
        errors="raise",
        utc=True
    )

    moc = ngay_goc.min()

    ket_thuc = moc + pd.to_timedelta(
        180, unit="D"
    )

    assert df_file["ngay_danh_gia"].between(
        moc, ket_thuc, inclusive="left"
    ).all()

    # 5. Kiểm tra mã đánh giá thuộc tập gốc
    assert df_file["ma_danh_gia"].isin(
        thong_tin["tap_goc"]["ma_danh_gia"]
    ).all()

    # 6. Sắp xếp để đối chiếu
    df_file = (
        df_file
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    df_moi = (
        df_moi
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    df_file = df_file[df_moi.columns]

    # 7. So sánh toàn bộ 10 cột
    pd.testing.assert_frame_equal(
        df_file,
        df_moi,
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-10
    )

    # 8. Kiểm tra người dùng và nhãn
    assert (
        df_file["ma_nguoi_dung"].nunique()
        == thong_tin["so_nguoi_dung"]
    )

    assert (
        (df_file["thich"] == 1).sum()
        == thong_tin["so_tich_cuc"]
    )

    # Mỗi người dùng phải có ít nhất một lượt thích
    so_thich_theo_nguoi = (
        df_file.groupby("ma_nguoi_dung")["thich"]
        .apply(lambda x: (x == 1).sum())
    )

    assert (so_thich_theo_nguoi >= 1).all()

    print(f"\n===== {ten.upper()} =====")
    print("File:", thong_tin["file"])
    print("Số tương tác:", len(df_file))
    print("Số cột:", df_file.shape[1])

    print(
        "Số người dùng:",
        df_file["ma_nguoi_dung"].nunique()
    )

    print(
        "Tương tác tích cực:",
        (df_file["thich"] == 1).sum()
    )

    print(
        "Mã đánh giá trùng:",
        df_file["ma_danh_gia"].duplicated().sum()
    )

    print("Cửa sổ 180 ngày: ĐẠT")
    print("Toàn bộ 10 cột: KHỚP")


print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 8.3 =====")
print("Hai file đánh giá: ĐẠT")
print("Không phát hiện sai lệch dữ liệu")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 56
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 8.3 – KIỂM TRA VÀ LƯU TẬP ĐÁNH GIÁ
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cac_tap_danh_gia = {
    "danh_gia_validation_180_ngay": danh_gia_validation,
    "danh_gia_test_180_ngay": danh_gia_test
}

# 1. Kiểm tra số lượng
assert len(danh_gia_validation) == 29415
assert len(danh_gia_test) == 16865

assert danh_gia_validation["ma_nguoi_dung"].nunique() == 6725
assert danh_gia_test["ma_nguoi_dung"].nunique() == 3186

# 2. Kiểm tra thời gian
assert (
    danh_gia_validation["ngay_danh_gia"].ge(moc_val)
    & danh_gia_validation["ngay_danh_gia"].lt(ket_thuc_val)
).all()

assert (
    danh_gia_test["ngay_danh_gia"].ge(moc_test)
    & danh_gia_test["ngay_danh_gia"].lt(ket_thuc_test)
).all()

# 3. Kiểm tra người dùng có lịch sử tích cực
assert set(danh_gia_validation["ma_nguoi_dung"]).issubset(
    nguoi_dung_thich_train
)

assert set(danh_gia_test["ma_nguoi_dung"]).issubset(
    nguoi_dung_thich_truoc_test
)


# ==================================================
# 4. KIỂM TRA VÀ LƯU TẬP ĐÁNH GIÁ AN TOÀN
# KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI
# ==================================================

so_lieu_ky_vong = {
    "danh_gia_validation_180_ngay": (29415, 6725, 26846),
    "danh_gia_test_180_ngay": (16865, 3186, 15851)
}

print("===== KIỂM TRA VÀ LƯU TẬP ĐÁNH GIÁ =====")

for ten, df_nguon in cac_tap_danh_gia.items():

    duong_dan = thu_muc / f"{ten}.csv"

    so_dong, so_nguoi, so_thich = so_lieu_ky_vong[ten]

    # 1. Kiểm tra dữ liệu trước khi lưu
    assert df_nguon.shape == (so_dong, 10)
    assert df_nguon["ma_danh_gia"].is_unique
    assert df_nguon["ma_nguoi_dung"].nunique() == so_nguoi
    assert (df_nguon["thich"] == 1).sum() == so_thich

    # 2. Chỉ tạo file khi chưa tồn tại
    if duong_dan.exists():
        print(f"\n{ten}.csv đã tồn tại. Không ghi đè.")
    else:
        df_nguon.to_csv(
            duong_dan,
            index=False,
            encoding="utf-8-sig",
            mode="x"
        )
        print(f"\nĐã tạo {ten}.csv")

    # 3. Đọc lại file
    kiem_tra = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    du_lieu_moi = df_nguon.copy()

    assert kiem_tra.shape == (so_dong, 10)
    assert set(kiem_tra.columns) == set(
        du_lieu_moi.columns
    )

    # 4. Chuẩn hóa thời gian
    for df in [kiem_tra, du_lieu_moi]:

        for cot in ["ngay_danh_gia", "ngay_dang"]:
            df[cot] = pd.to_datetime(
                df[cot],
                errors="raise",
                utc=True
            )

            assert df[cot].notna().all()

        assert df["ma_danh_gia"].is_unique

    # 5. Sắp xếp theo mã đánh giá
    kiem_tra = (
        kiem_tra
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    du_lieu_moi = (
        du_lieu_moi
        .sort_values("ma_danh_gia")
        .reset_index(drop=True)
    )

    # Đồng nhất thứ tự cột
    kiem_tra = kiem_tra[du_lieu_moi.columns]

    # 6. Đối chiếu toàn bộ dữ liệu
    pd.testing.assert_frame_equal(
        kiem_tra,
        du_lieu_moi,
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-10
    )

    print("Số tương tác:", len(kiem_tra))
    print(
        "Số người dùng:",
        kiem_tra["ma_nguoi_dung"].nunique()
    )
    print(
        "Tương tác tích cực:",
        (kiem_tra["thich"] == 1).sum()
    )
    print("Số cột:", kiem_tra.shape[1])
    print("Toàn bộ 10 cột: KHỚP")


print("\n===== HOÀN THÀNH BƯỚC 8 =====")
print("Hai file đánh giá: ĐẠT")
print("Không ghi đè file đã tồn tại")


#### CELL 59

# ==================================================
# KIỂM TOÁN BƯỚC 9.1 – MỐC DỰ ĐOÁN
# CHỈ ĐỌC – KHÔNG THAY ĐỔI HOẶC LƯU DỮ LIỆU
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu
cac_tap = {
    "Validation": (
        "validation.csv",
        "danh_gia_validation_180_ngay.csv"
    ),
    "Test": (
        "test.csv",
        "danh_gia_test_180_ngay.csv"
    )
}

cong_thuc = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="raise",
    utc=True
)

assert cong_thuc["ma_cong_thuc"].is_unique
assert cong_thuc["ngay_dang"].notna().all()

# 2. Kiểm toán từng tập
for ten, (file_goc, file_loc) in cac_tap.items():

    goc = pd.read_csv(
        THU_MUC / file_goc,
        usecols=["ma_danh_gia", "ngay_danh_gia"]
    )

    da_loc = pd.read_csv(
        THU_MUC / file_loc,
        usecols=[
            "ma_danh_gia",
            "ma_cong_thuc",
            "ngay_danh_gia",
            "thich"
        ]
    )

    # 3. Chuẩn hóa thời gian
    for df in [goc, da_loc]:
        df["ngay_danh_gia"] = pd.to_datetime(
            df["ngay_danh_gia"],
            errors="raise",
            utc=True
        )

    # 4. Hai cách xác định mốc
    moc_dung = goc["ngay_danh_gia"].min()

    moc_buoc_9 = da_loc["ngay_danh_gia"].min()

    # 5. Tính độ lệch
    do_lech = (
        moc_buoc_9 - moc_dung
    ).total_seconds()

    # 6. Kiểm tra công thức có sẵn ở hai mốc
    so_ct_moc_dung = (
        cong_thuc["ngay_dang"] <= moc_dung
    ).sum()

    so_ct_moc_b9 = (
        cong_thuc["ngay_dang"] <= moc_buoc_9
    ).sum()

    # 7. Kiểm tra
    assert moc_buoc_9 >= moc_dung

    assert da_loc["ma_danh_gia"].isin(
        goc["ma_danh_gia"]
    ).all()

    # 8. Hiển thị kết quả
    print(f"\n===== {ten.upper()} =====")

    print("Mốc đúng từ Bước 6:", moc_dung)
    print("Mốc đang dùng ở Bước 9:", moc_buoc_9)

    print(
        "Chênh lệch (giây):",
        do_lech
    )

    print(
        "Hai mốc hoàn toàn giống nhau:",
        moc_dung == moc_buoc_9
    )

    print(
        "Công thức có sẵn tại mốc đúng:",
        so_ct_moc_dung
    )

    print(
        "Công thức có sẵn tại mốc Bước 9:",
        so_ct_moc_b9
    )

    print(
        "Số công thức chênh lệch:",
        so_ct_moc_b9 - so_ct_moc_dung
    )

    if moc_dung == moc_buoc_9:
        print("Kết quả: MỐC THỜI GIAN KHỚP")
    else:
        print("Kết quả: CẦN KIỂM TRA MỐC BƯỚC 9")


print("\n===== HOÀN TẤT KIỂM TOÁN MỐC =====")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 60
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 9.1 – KIỂM TRA GROUND TRUTH HỢP LỆ
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"],
    low_memory=False
)

train = pd.read_csv(thu_muc / "train.csv", low_memory=False)

validation = pd.read_csv(
    thu_muc / "validation.csv",
    low_memory=False
)

danh_gia_validation = pd.read_csv(
    thu_muc / "danh_gia_validation_180_ngay.csv",
    low_memory=False
)

danh_gia_test = pd.read_csv(
    thu_muc / "danh_gia_test_180_ngay.csv",
    low_memory=False
)

# 2. Chuẩn hóa thời gian
cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="coerce",
    utc=True
)

for df in [validation, danh_gia_validation, danh_gia_test]:
    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        errors="coerce",
        utc=True
    )

assert cong_thuc["ngay_dang"].notna().all()

# 3. Xác định mốc dự đoán
moc_val = danh_gia_validation["ngay_danh_gia"].min()
moc_test = danh_gia_test["ngay_danh_gia"].min()

# 4. Tập công thức đã tương tác trong lịch sử
lich_su_val = set(
    zip(train["ma_nguoi_dung"], train["ma_cong_thuc"])
)

du_lieu_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

lich_su_test = set(
    zip(
        du_lieu_truoc_test["ma_nguoi_dung"],
        du_lieu_truoc_test["ma_cong_thuc"]
    )
)

# 5. Hàm kiểm tra Ground Truth
def kiem_tra_ground_truth(df, moc, lich_su, ten):

    # Chỉ lấy tương tác tích cực
    tich_cuc = df.loc[
        df["thich"] == 1,
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ].copy()

    so_tich_cuc_ban_dau = len(tich_cuc)

    # Kiểm tra công thức đã tương tác
    da_tuong_tac = [
        (u, i) in lich_su
        for u, i in zip(
            tich_cuc["ma_nguoi_dung"],
            tich_cuc["ma_cong_thuc"]
        )
    ]

    tich_cuc["da_tuong_tac"] = da_tuong_tac

    # Ghép ngày đăng công thức
    tich_cuc = tich_cuc.merge(
        cong_thuc,
        on="ma_cong_thuc",
        how="left",
        validate="many_to_one"
    )

    # Kiểm tra công thức đã tồn tại tại mốc dự đoán
    tich_cuc["co_san"] = (
        tich_cuc["ngay_dang"] <= moc
    )

    # Ground Truth hợp lệ
    hop_le = tich_cuc.loc[
        (~tich_cuc["da_tuong_tac"])
        & (tich_cuc["co_san"])
    ]

    print(f"\n===== {ten} =====")
    print("Tương tác tích cực ban đầu:", so_tich_cuc_ban_dau)
    print("Đã tương tác trong lịch sử:", tich_cuc["da_tuong_tac"].sum())
    print("Công thức có sẵn tại mốc dự đoán:", tich_cuc["co_san"].sum())
    print("Ground Truth hợp lệ:", len(hop_le))
    print(
        "Người dùng có Ground Truth hợp lệ:",
        hop_le["ma_nguoi_dung"].nunique()
    )

    return hop_le


# 6. Kiểm tra Validation
ground_truth_val_tam = kiem_tra_ground_truth(
    danh_gia_validation,
    moc_val,
    lich_su_val,
    "VALIDATION"
)

# 7. Kiểm tra Test
ground_truth_test_tam = kiem_tra_ground_truth(
    danh_gia_test,
    moc_test,
    lich_su_test,
    "TEST"
)


#### CELL 62
# ==================================================
# KIỂM TOÁN BƯỚC 9.2 – ĐIỀU KIỆN GROUND TRUTH
# CHỈ ĐỌC – KHÔNG THAY ĐỔI HOẶC GHI FILE
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc danh mục công thức
ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    errors="raise",
    utc=True
)

assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()

ngay_dang_ct = ct.set_index(
    "ma_cong_thuc"
)["ngay_dang"]


# 2. Đọc các tập dữ liệu
train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=["ma_nguoi_dung", "ma_cong_thuc"]
)

val_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia"
    ]
)

test_kt = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=["ngay_danh_gia"]
)

dg_val = pd.read_csv(
    THU_MUC / "danh_gia_validation_180_ngay.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "thich"
    ]
)

dg_test = pd.read_csv(
    THU_MUC / "danh_gia_test_180_ngay.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "thich"
    ]
)

# 3. Mốc dự đoán cố định theo Bước 6
moc_val = pd.to_datetime(
    val_kt["ngay_danh_gia"],
    errors="raise",
    utc=True
).min()

moc_test = pd.to_datetime(
    test_kt["ngay_danh_gia"],
    errors="raise",
    utc=True
).min()

# 4. Chuẩn bị lịch sử
lich_su_val = set(
    zip(
        train_kt["ma_nguoi_dung"],
        train_kt["ma_cong_thuc"]
    )
)

truoc_test = pd.concat(
    [
        train_kt,
        val_kt[["ma_nguoi_dung", "ma_cong_thuc"]]
    ],
    ignore_index=True
)

lich_su_test = set(
    zip(
        truoc_test["ma_nguoi_dung"],
        truoc_test["ma_cong_thuc"]
    )
)


# 5. Hàm kiểm toán
def kiem_toan_gt(df, lich_su, moc, ten,
                 so_gt_ky_vong, so_nguoi_ky_vong):

    # Chỉ lấy tương tác tích cực
    tich_cuc = df.loc[
        df["thich"] == 1,
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ].copy()

    # Kiểm tra trùng cặp người dùng - công thức
    so_trung = tich_cuc.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).sum()

    # Kiểm tra đã tương tác trước đó
    da_tuong_tac = pd.Series(
        [
            (u, i) in lich_su
            for u, i in zip(
                tich_cuc["ma_nguoi_dung"],
                tich_cuc["ma_cong_thuc"]
            )
        ],
        index=tich_cuc.index
    )

    # Ghép ngày đăng công thức
    ngay_dang = tich_cuc[
        "ma_cong_thuc"
    ].map(ngay_dang_ct)

    khong_co_ngay_dang = ngay_dang.isna()

    # Công thức có sẵn tại mốc dự đoán
    co_san = ngay_dang.le(moc)

    # Ba điều kiện Ground Truth
    hop_le = (
        ~da_tuong_tac
        & co_san
        & ~khong_co_ngay_dang
    )

    gt = tich_cuc.loc[hop_le].copy()

    # Thống kê số người dùng mất hết Ground Truth
    nguoi_ban_dau = set(
        tich_cuc["ma_nguoi_dung"]
    )

    nguoi_con_gt = set(
        gt["ma_nguoi_dung"]
    )

    nguoi_mat_gt = nguoi_ban_dau - nguoi_con_gt

    # In kết quả
    print(f"\n===== {ten.upper()} =====")

    print("Tương tác tích cực ban đầu:", len(tich_cuc))
    print("Cặp người dùng - công thức trùng:", so_trung)

    print(
        "Đã tương tác trong lịch sử:",
        int(da_tuong_tac.sum())
    )

    print(
        "Không tìm thấy ngày đăng:",
        int(khong_co_ngay_dang.sum())
    )

    print(
        "Công thức chưa có sẵn:",
        int((~co_san & ~khong_co_ngay_dang).sum())
    )

    print("Ground Truth hợp lệ:", len(gt))
    print("Người dùng ban đầu:", len(nguoi_ban_dau))
    print("Người dùng còn Ground Truth:", len(nguoi_con_gt))
    print("Người dùng mất hết Ground Truth:", len(nguoi_mat_gt))

    # Kiểm tra toàn vẹn
    assert so_trung == 0
    assert khong_co_ngay_dang.sum() == 0

    assert len(gt) == so_gt_ky_vong
    assert len(nguoi_con_gt) == so_nguoi_ky_vong

    assert not da_tuong_tac.loc[hop_le].any()
    assert co_san.loc[hop_le].all()

    print("Kiểm tra ba điều kiện: ĐẠT")


# 6. Kiểm toán Validation
kiem_toan_gt(
    dg_val,
    lich_su_val,
    moc_val,
    "Validation",
    25648,
    6666
)

# 7. Kiểm toán Test
kiem_toan_gt(
    dg_test,
    lich_su_test,
    moc_test,
    "Test",
    14144,
    3138
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 9.2 =====")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 63
# ==================================================
# KIỂM TOÁN BƯỚC 9.3 – HAI FILE GROUND TRUTH
# CHỈ ĐỌC – KHÔNG GHI ĐÈ DỮ LIỆU
# ==================================================

import pandas as pd
import json
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc danh mục công thức
ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    errors="raise",
    utc=True
)

assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()

ngay_dang = ct.set_index("ma_cong_thuc")["ngay_dang"]

# 2. Đọc dữ liệu nguồn
cot_lich_su = ["ma_nguoi_dung", "ma_cong_thuc"]

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot_lich_su
)

val_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_lich_su + ["ngay_danh_gia"]
)

test_kt = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=["ngay_danh_gia"]
)

moc_val = pd.to_datetime(
    val_kt["ngay_danh_gia"], utc=True
).min()

moc_test = pd.to_datetime(
    test_kt["ngay_danh_gia"], utc=True
).min()

truoc_test = pd.concat(
    [train_kt, val_kt[cot_lich_su]],
    ignore_index=True
)

# 3. Hàm kiểm toán
def kiem_toan_file_gt(
    ten, file_danh_gia, lich_su, moc,
    so_nguoi, so_cong_thuc
):

    dg = pd.read_csv(
        THU_MUC / file_danh_gia,
        usecols=cot_lich_su + ["thich"]
    )

    # Tạo lại Ground Truth từ dữ liệu nguồn
    tich_cuc = dg.loc[
        dg["thich"] == 1, cot_lich_su
    ].copy()

    lich_su_pairs = set(
        zip(
            lich_su["ma_nguoi_dung"],
            lich_su["ma_cong_thuc"]
        )
    )

    da_tuong_tac = [
        (u, i) in lich_su_pairs
        for u, i in zip(
            tich_cuc["ma_nguoi_dung"],
            tich_cuc["ma_cong_thuc"]
        )
    ]

    co_san = (
        tich_cuc["ma_cong_thuc"]
        .map(ngay_dang)
        .le(moc)
    )

    gt_moi = tich_cuc.loc[
        (~pd.Series(da_tuong_tac, index=tich_cuc.index))
        & co_san
    ].drop_duplicates()

    # 4. Đọc file Ground Truth đã lưu
    file_gt = THU_MUC / f"ground_truth_{ten}.csv"

    assert file_gt.exists(), f"Không tìm thấy: {file_gt}"

    gt_cu = pd.read_csv(
        file_gt,
        low_memory=False
    )

    cot_ky_vong = {
        "ma_nguoi_dung",
        "cong_thuc_ground_truth",
        "so_cong_thuc_ground_truth"
    }

    assert set(gt_cu.columns) == cot_ky_vong
    assert gt_cu["ma_nguoi_dung"].is_unique
    assert gt_cu["ma_nguoi_dung"].notna().all()

    # 5. Chuyển JSON thành danh sách
    gt_cu["cong_thuc_ground_truth"] = (
        gt_cu["cong_thuc_ground_truth"]
        .apply(json.loads)
    )

    assert gt_cu["cong_thuc_ground_truth"].apply(
        lambda ds: isinstance(ds, list) and len(ds) > 0
    ).all()

    # 6. Kiểm tra số lượng và trùng lặp
    assert (
        gt_cu["so_cong_thuc_ground_truth"]
        == gt_cu["cong_thuc_ground_truth"].apply(len)
    ).all()

    assert gt_cu["cong_thuc_ground_truth"].apply(
        lambda ds: len(ds) == len(set(ds))
    ).all()

    # 7. Đối chiếu chính xác cặp người dùng - công thức
    cap_moi = set(
        zip(
            gt_moi["ma_nguoi_dung"],
            gt_moi["ma_cong_thuc"]
        )
    )

    cap_cu = {
        (u, i)
        for u, ds in zip(
            gt_cu["ma_nguoi_dung"],
            gt_cu["cong_thuc_ground_truth"]
        )
        for i in ds
    }

    thieu = cap_moi - cap_cu
    thua = cap_cu - cap_moi

    print(f"\n===== GROUND TRUTH {ten.upper()} =====")
    print("Số người dùng:", len(gt_cu))
    print(
        "Số công thức Ground Truth:",
        gt_cu["so_cong_thuc_ground_truth"].sum()
    )
    print("Cặp người dùng - công thức bị thiếu:", len(thieu))
    print("Cặp người dùng - công thức bị thừa:", len(thua))

    # 8. Kiểm tra bắt buộc
    assert len(gt_cu) == so_nguoi
    assert len(gt_moi) == so_cong_thuc

    assert (
        gt_cu["so_cong_thuc_ground_truth"].sum()
        == so_cong_thuc
    )

    assert len(thieu) == 0
    assert len(thua) == 0

    print("Danh sách Ground Truth: KHỚP")
    print("Kiểm tra toàn vẹn: ĐẠT")


# 9. Kiểm toán Validation
kiem_toan_file_gt(
    "validation",
    "danh_gia_validation_180_ngay.csv",
    train_kt,
    moc_val,
    6666,
    25648
)

# 10. Kiểm toán Test
kiem_toan_file_gt(
    "test",
    "danh_gia_test_180_ngay.csv",
    truoc_test,
    moc_test,
    3138,
    14144
)

print("\n===== HOÀN THÀNH KIỂM TOÁN BƯỚC 9.3 =====")
print("Hai file Ground Truth: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 64
import pandas as pd
import json
from pathlib import Path

# ==========================================
# BƯỚC 9.2 – TẠO VÀ LƯU GROUND TRUTH
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

def tao_va_luu_ground_truth(du_lieu, ten):

    # 1. Chỉ giữ thông tin người dùng và công thức
    du_lieu = du_lieu[
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ].copy()

    # 2. Loại trùng cặp người dùng – công thức
    du_lieu = du_lieu.drop_duplicates(
        subset=["ma_nguoi_dung", "ma_cong_thuc"]
    )

    # 3. Nhóm công thức theo người dùng
    ground_truth = (
        du_lieu.groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(list)
        .reset_index()
        .rename(columns={
            "ma_cong_thuc": "cong_thuc_ground_truth"
        })
    )

    # 4. Đếm số công thức Ground Truth
    ground_truth["so_cong_thuc_ground_truth"] = (
        ground_truth["cong_thuc_ground_truth"].apply(len)
    )

    # 5. Kiểm tra tính toàn vẹn
    assert ground_truth["ma_nguoi_dung"].is_unique

    assert (
        ground_truth["so_cong_thuc_ground_truth"] > 0
    ).all()

    assert (
        ground_truth["so_cong_thuc_ground_truth"].sum()
        == len(du_lieu)
    )

    # 6. Chuyển danh sách thành JSON
    ground_truth_luu = ground_truth.copy()

    ground_truth_luu["cong_thuc_ground_truth"] = (
        ground_truth_luu["cong_thuc_ground_truth"].apply(
            lambda ds: json.dumps(
                [int(ma) for ma in ds],
                ensure_ascii=False
            )
        )
    )

    
    # ==========================================
    # 7. LƯU AN TOÀN – KHÔNG GHI ĐÈ FILE CŨ
    # ==========================================

    duong_dan = thu_muc / f"ground_truth_{ten}.csv"

    if duong_dan.exists():
        print(f"\n{duong_dan.name} đã tồn tại. Không ghi đè.")
    else:
        ground_truth_luu.to_csv(
            duong_dan,
            index=False,
            encoding="utf-8-sig",
            mode="x"
        )
        print(f"\nĐã tạo {duong_dan.name}")

    # ==========================================
    # 8. ĐỌC LẠI VÀ KIỂM TRA TOÀN BỘ GROUND TRUTH
    # ==========================================

    doc_lai = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    assert doc_lai.shape == (len(ground_truth), 3)
    assert set(doc_lai.columns) == set(ground_truth.columns)
    assert doc_lai["ma_nguoi_dung"].is_unique

    # Chuyển chuỗi JSON về danh sách
    doc_lai["cong_thuc_ground_truth"] = (
        doc_lai["cong_thuc_ground_truth"]
        .apply(json.loads)
    )

    # Kiểm tra kiểu danh sách
    assert doc_lai["cong_thuc_ground_truth"].apply(
        lambda ds: isinstance(ds, list)
    ).all()

    # Kiểm tra số công thức mỗi người dùng
    assert (
        doc_lai["so_cong_thuc_ground_truth"]
        == doc_lai["cong_thuc_ground_truth"].apply(len)
    ).all()

    # Kiểm tra không trùng công thức
    assert doc_lai["cong_thuc_ground_truth"].apply(
        lambda ds: len(ds) == len(set(ds))
    ).all()

    # Tạo từ điển Ground Truth kỳ vọng
    gt_ky_vong = {
        int(u): set(map(int, ds))
        for u, ds in zip(
            ground_truth["ma_nguoi_dung"],
            ground_truth["cong_thuc_ground_truth"]
        )
    }

    # Tạo từ điển Ground Truth đã lưu
    gt_da_luu = {
        int(u): set(map(int, ds))
        for u, ds in zip(
            doc_lai["ma_nguoi_dung"],
            doc_lai["cong_thuc_ground_truth"]
        )
    }

    # Đối chiếu tất cả người dùng và công thức
    assert gt_da_luu == gt_ky_vong, (
        "Ground Truth đã lưu khác dữ liệu vừa tạo"
    )

    assert (
        doc_lai["so_cong_thuc_ground_truth"].sum()
        == len(du_lieu)
    )

    print(f"\n===== GROUND TRUTH {ten.upper()} =====")
    print("Số người dùng:", len(doc_lai))
    print(
        "Tổng công thức Ground Truth:",
        doc_lai["so_cong_thuc_ground_truth"].sum()
    )
    print(
        "Trung bình công thức/người dùng:",
        round(
            doc_lai["so_cong_thuc_ground_truth"].mean(),
            2
        )
    )
    print("Danh sách Ground Truth: KHỚP")
    print("Kiểm tra toàn vẹn: ĐẠT")
    print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")




# Tạo Ground Truth Validation
ground_truth_validation = tao_va_luu_ground_truth(
    ground_truth_val_tam,
    "validation"
)

# Tạo Ground Truth Test
ground_truth_test = tao_va_luu_ground_truth(
    ground_truth_test_tam,
    "test"
)

print("\n===== HOÀN THÀNH BƯỚC 9 =====")


#### CELL 68

import pandas as pd
import json
from pathlib import Path

# ==========================================
# BƯỚC 10.1 – KHẢO SÁT TẬP ỨNG VIÊN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc danh mục công thức
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"],
    low_memory=False
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="coerce",
    utc=True
)

assert cong_thuc["ngay_dang"].notna().all()
assert cong_thuc["ma_cong_thuc"].is_unique

# 2. Đọc Ground Truth
ground_truth_validation = pd.read_csv(
    thu_muc / "ground_truth_validation.csv",
    low_memory=False
)

ground_truth_test = pd.read_csv(
    thu_muc / "ground_truth_test.csv",
    low_memory=False
)

# 3. Xác định mốc dự đoán cố định
moc_val = pd.Timestamp("2010-06-25 05:57:57", tz="UTC")
moc_test = pd.Timestamp("2013-02-14 19:11:31", tz="UTC")

# 4. Danh mục công thức có sẵn
ung_vien_val = set(
    cong_thuc.loc[
        cong_thuc["ngay_dang"] <= moc_val,
        "ma_cong_thuc"
    ]
)

ung_vien_test = set(
    cong_thuc.loc[
        cong_thuc["ngay_dang"] <= moc_test,
        "ma_cong_thuc"
    ]
)

# 5. Hàm lấy tất cả công thức Ground Truth
def lay_cong_thuc_ground_truth(df):
    tat_ca = set()

    for chuoi in df["cong_thuc_ground_truth"]:
        tat_ca.update(json.loads(chuoi))

    return tat_ca

gt_val = lay_cong_thuc_ground_truth(
    ground_truth_validation
)

gt_test = lay_cong_thuc_ground_truth(
    ground_truth_test
)

# 6. Thống kê
print("===== KHẢO SÁT TẬP ỨNG VIÊN =====")

print("Tổng công thức sạch:", len(cong_thuc))

print("\nVALIDATION")
print("Công thức có sẵn:", len(ung_vien_val))
print("Công thức Ground Truth duy nhất:", len(gt_val))
print(
    "Ground Truth ngoài danh mục:",
    len(gt_val - ung_vien_val)
)

print("\nTEST")
print("Công thức có sẵn:", len(ung_vien_test))
print("Công thức Ground Truth duy nhất:", len(gt_test))
print(
    "Ground Truth ngoài danh mục:",
    len(gt_test - ung_vien_test)
)

# 7. Kiểm tra bao phủ
assert gt_val.issubset(ung_vien_val)
assert gt_test.issubset(ung_vien_test)

print("\nKiểm tra bao phủ Ground Truth: ĐẠT")


#### CELL 69

# ==================================================
# KIỂM TOÁN BƯỚC 10.1 – DANH MỤC ỨNG VIÊN
# VÀ KHẢ NĂNG BAO PHỦ GROUND TRUTH
#
# CHỈ ĐỌC – KHÔNG TẠO, SỬA HAY GHI ĐÈ FILE
# ==================================================

import pandas as pd
import json
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# ==================================================
# 1. ĐỌC DANH MỤC CÔNG THỨC SẠCH
# ==================================================

ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"],
    low_memory=False
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    errors="raise",
    utc=True
)

assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()
assert len(ct) == 447046

tat_ca_cong_thuc = set(
    ct["ma_cong_thuc"].astype(int)
)

print("===== DANH MỤC CÔNG THỨC SẠCH =====")
print("Tổng công thức:", len(ct))
print("Mã công thức trùng:", ct["ma_cong_thuc"].duplicated().sum())
print("Ngày đăng thiếu:", ct["ngay_dang"].isna().sum())


# ==================================================
# 2. HÀM KIỂM TOÁN THEO GIAI ĐOẠN
# ==================================================

def kiem_toan_danh_muc(
    ten,
    file_giai_doan,
    moc_ky_vong,
    so_cong_thuc_ky_vong,
    so_nguoi_ky_vong,
    so_cap_gt_ky_vong
):

    # 2.1. Lấy mốc từ tập dữ liệu gốc
    df_giai_doan = pd.read_csv(
        THU_MUC / file_giai_doan,
        usecols=["ngay_danh_gia"]
    )

    moc = pd.to_datetime(
        df_giai_doan["ngay_danh_gia"],
        errors="raise",
        utc=True
    ).min()

    assert moc == pd.Timestamp(moc_ky_vong)

    # 2.2. Danh mục có sẵn tại thời điểm dự đoán
    danh_muc = set(
        ct.loc[
            ct["ngay_dang"] <= moc,
            "ma_cong_thuc"
        ].astype(int)
    )

    assert len(danh_muc) == so_cong_thuc_ky_vong
    assert danh_muc.issubset(tat_ca_cong_thuc)

    # 2.3. Đọc Ground Truth đã kiểm toán ở Bước 9
    gt_df = pd.read_csv(
        THU_MUC / f"ground_truth_{ten}.csv",
        low_memory=False
    )

    assert set(gt_df.columns) == {
        "ma_nguoi_dung",
        "cong_thuc_ground_truth",
        "so_cong_thuc_ground_truth"
    }

    assert gt_df["ma_nguoi_dung"].is_unique
    assert len(gt_df) == so_nguoi_ky_vong

    # 2.4. Kiểm tra toàn bộ Ground Truth
    cong_thuc_gt_duy_nhat = set()

    tong_cap_gt = 0
    tong_cap_ngoai_danh_muc = 0
    nguoi_dung_co_gt_ngoai_danh_muc = 0
    so_danh_sach_co_trung = 0

    for dong in gt_df.itertuples(index=False):

        ds = json.loads(
            dong.cong_thuc_ground_truth
        )

        assert isinstance(ds, list)
        assert len(ds) > 0

        ds = [int(ma) for ma in ds]

        # Số công thức trong danh sách phải đúng
        assert len(ds) == int(
            dong.so_cong_thuc_ground_truth
        )

        # Phát hiện trùng công thức trong cùng người dùng
        if len(ds) != len(set(ds)):
            so_danh_sach_co_trung += 1

        # Kiểm tra các công thức ngoài danh mục
        ngoai_danh_muc = [
            ma for ma in ds
            if ma not in danh_muc
        ]

        if ngoai_danh_muc:
            nguoi_dung_co_gt_ngoai_danh_muc += 1

        tong_cap_ngoai_danh_muc += len(
            ngoai_danh_muc
        )

        tong_cap_gt += len(ds)

        cong_thuc_gt_duy_nhat.update(ds)

    # 2.5. Bao phủ theo công thức duy nhất
    gt_ngoai_danh_muc = (
        cong_thuc_gt_duy_nhat - danh_muc
    )

    so_gt_duy_nhat = len(
        cong_thuc_gt_duy_nhat
    )

    so_gt_duy_nhat_hop_le = (
        so_gt_duy_nhat - len(gt_ngoai_danh_muc)
    )

    ty_le_bao_phu_duy_nhat = (
        so_gt_duy_nhat_hop_le
        / so_gt_duy_nhat
        * 100
    )

    # 2.6. Bao phủ theo cặp người dùng - công thức
    so_cap_gt_hop_le = (
        tong_cap_gt - tong_cap_ngoai_danh_muc
    )

    ty_le_bao_phu_cap = (
        so_cap_gt_hop_le
        / tong_cap_gt
        * 100
    )

    # ==================================================
    # 3. HIỂN THỊ KẾT QUẢ
    # ==================================================

    print(f"\n===== {ten.upper()} =====")

    print("Mốc dự đoán:", moc)

    print(
        "Công thức có sẵn:",
        len(danh_muc)
    )

    print(
        "Công thức chưa có sẵn:",
        len(tat_ca_cong_thuc - danh_muc)
    )

    print("Người dùng Ground Truth:", len(gt_df))
    print("Tổng cặp Ground Truth:", tong_cap_gt)

    print(
        "Công thức Ground Truth duy nhất:",
        so_gt_duy_nhat
    )

    print(
        "Công thức Ground Truth ngoài danh mục:",
        len(gt_ngoai_danh_muc)
    )

    print(
        "Cặp Ground Truth ngoài danh mục:",
        tong_cap_ngoai_danh_muc
    )

    print(
        "Người dùng có Ground Truth ngoài danh mục:",
        nguoi_dung_co_gt_ngoai_danh_muc
    )

    print(
        "Danh sách Ground Truth có trùng công thức:",
        so_danh_sach_co_trung
    )

    print(
        "Bao phủ công thức Ground Truth duy nhất:",
        f"{ty_le_bao_phu_duy_nhat:.2f}%"
    )

    print(
        "Bao phủ cặp người dùng - công thức:",
        f"{ty_le_bao_phu_cap:.2f}%"
    )

    # ==================================================
    # 4. KIỂM TRA BẮT BUỘC
    # ==================================================

    assert tong_cap_gt == so_cap_gt_ky_vong
    assert so_danh_sach_co_trung == 0

    assert len(gt_ngoai_danh_muc) == 0
    assert tong_cap_ngoai_danh_muc == 0
    assert nguoi_dung_co_gt_ngoai_danh_muc == 0

    assert ty_le_bao_phu_duy_nhat == 100.0
    assert ty_le_bao_phu_cap == 100.0

    print("Kiểm tra bao phủ Ground Truth: ĐẠT")


# ==================================================
# 5. KIỂM TOÁN VALIDATION
# ==================================================

kiem_toan_danh_muc(
    ten="validation",
    file_giai_doan="validation.csv",
    moc_ky_vong="2010-06-25 05:57:57+00:00",
    so_cong_thuc_ky_vong=356043,
    so_nguoi_ky_vong=6666,
    so_cap_gt_ky_vong=25648
)


# ==================================================
# 6. KIỂM TOÁN TEST
# ==================================================

kiem_toan_danh_muc(
    ten="test",
    file_giai_doan="test.csv",
    moc_ky_vong="2013-02-14 19:11:31+00:00",
    so_cong_thuc_ky_vong=409544,
    so_nguoi_ky_vong=3138,
    so_cap_gt_ky_vong=14144
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 10.1 =====")
print("Hai danh mục ứng viên: ĐẠT")
print("Ground Truth được bao phủ: 100%")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 73
import pandas as pd
import json
from pathlib import Path

# ==========================================
# BƯỚC 10.2 – ƯỚC TÍNH QUY MÔ TẬP ỨNG VIÊN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

ground_truth_validation = pd.read_csv(
    thu_muc / "ground_truth_validation.csv",
    low_memory=False
)

ground_truth_test = pd.read_csv(
    thu_muc / "ground_truth_test.csv",
    low_memory=False
)

# Số công thức chưa quan sát dự kiến lấy mẫu
so_ung_vien_lay_mau = 999

ket_qua = []

for ten, df in [
    ("Validation", ground_truth_validation),
    ("Test", ground_truth_test)
]:

    # Số Ground Truth của từng người dùng
    so_gt = df["cong_thuc_ground_truth"].apply(
        lambda x: len(json.loads(x))
    )

    # Mỗi người dùng có toàn bộ Ground Truth + 999 ứng viên
    so_ung_vien = so_gt + so_ung_vien_lay_mau

    ket_qua.append({
        "tap_du_lieu": ten,
        "so_nguoi_dung": len(df),
        "tong_ground_truth": int(so_gt.sum()),
        "tong_ung_vien_du_kien": int(so_ung_vien.sum()),
        "ung_vien_trung_binh": round(so_ung_vien.mean(), 2),
        "ung_vien_lon_nhat": int(so_ung_vien.max())
    })

bang_quy_mo = pd.DataFrame(ket_qua)

print("===== QUY MÔ TẬP ỨNG VIÊN DỰ KIẾN =====")
print(bang_quy_mo.to_string(index=False))

print("\nTổng số cặp người dùng – công thức dự kiến:")
print(
    f"{bang_quy_mo['tong_ung_vien_du_kien'].sum():,}"
)

print("\nLưu ý: Đây là số lượng dự kiến, chưa tạo ứng viên.")


#### CELL 74

# ==========================================================
# KIỂM TOÁN BƯỚC 10.2 – QUY MÔ ỨNG VIÊN LẤY MẪU
# CHỈ ĐỌC – KHÔNG TẠO HAY GHI ĐÈ FILE
# ==========================================================

import pandas as pd
import json
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

SO_MAU = 999

# 1. Đọc danh mục công thức
ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    errors="raise",
    utc=True
)

assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()

# 2. Đọc lịch sử
cot_lich_su = ["ma_nguoi_dung", "ma_cong_thuc"]

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot_lich_su
)

val_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_lich_su
)

# 3. Tạo lịch sử dưới dạng tập hợp
def tao_lich_su_kiem_toan(df):
    return (
        df.groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(lambda x: set(map(int, x)))
        .to_dict()
    )

lich_su_val = tao_lich_su_kiem_toan(train_kt)

lich_su_test = tao_lich_su_kiem_toan(
    pd.concat(
        [train_kt, val_kt],
        ignore_index=True
    )
)

# 4. Hàm kiểm toán quy mô
def kiem_toan_quy_mo(
    ten,
    moc,
    lich_su,
    so_nguoi_ky_vong,
    so_gt_ky_vong,
    tong_dong_ky_vong
):

    gt_df = pd.read_csv(
        THU_MUC / f"ground_truth_{ten}.csv",
        low_memory=False
    )

    danh_muc = set(
        ct.loc[
            ct["ngay_dang"] <= moc,
            "ma_cong_thuc"
        ].astype(int)
    )

    assert gt_df["ma_nguoi_dung"].is_unique
    assert len(gt_df) == so_nguoi_ky_vong

    tong_gt = 0
    tong_mau = 0

    so_nguoi_khong_du_999 = 0
    so_nguoi_du_999 = 0

    so_luong_mau_co_the = []
    so_ung_vien_moi_nguoi = []

    for dong in gt_df.itertuples(index=False):

        u = int(dong.ma_nguoi_dung)

        ds_gt = [
            int(ma)
            for ma in json.loads(
                dong.cong_thuc_ground_truth
            )
        ]

        gt = set(ds_gt)

        assert len(gt) == len(ds_gt)
        assert len(gt) > 0

        assert len(gt) == int(
            dong.so_cong_thuc_ground_truth
        )

        da_tuong_tac = lich_su.get(u, set())

        # Ground Truth phải có sẵn tại mốc dự đoán
        assert gt.issubset(danh_muc)

        # Không trùng với lịch sử
        assert gt.isdisjoint(da_tuong_tac)

        # Số công thức lịch sử thuộc danh mục
        so_da_tuong_tac_hop_le = len(
            da_tuong_tac & danh_muc
        )

        # Quy mô tập có thể lấy mẫu:
        # Danh mục - Lịch sử - Ground Truth
        so_co_the_lay_mau = (
            len(danh_muc)
            - so_da_tuong_tac_hop_le
            - len(gt)
        )

        assert so_co_the_lay_mau >= 0

        # Khớp logic min(SO_MAU, len(tap_lay_mau))
        so_mau_thuc_te = min(
            SO_MAU,
            so_co_the_lay_mau
        )

        if so_co_the_lay_mau >= SO_MAU:
            so_nguoi_du_999 += 1
        else:
            so_nguoi_khong_du_999 += 1

        tong_gt += len(gt)
        tong_mau += so_mau_thuc_te

        so_luong_mau_co_the.append(
            so_co_the_lay_mau
        )

        so_ung_vien_moi_nguoi.append(
            len(gt) + so_mau_thuc_te
        )

    tong_ung_vien = tong_gt + tong_mau

    print(f"\n===== {ten.upper()} =====")

    print("Số người dùng:", len(gt_df))
    print("Số công thức trong danh mục:", len(danh_muc))

    print("Tổng Ground Truth:", tong_gt)

    print(
        "Người dùng đủ 999 ứng viên lấy mẫu:",
        so_nguoi_du_999
    )

    print(
        "Người dùng không đủ 999 ứng viên:",
        so_nguoi_khong_du_999
    )

    print(
        "Số công thức có thể lấy mẫu ít nhất:",
        min(so_luong_mau_co_the)
    )

    print(
        "Số công thức có thể lấy mẫu nhiều nhất:",
        max(so_luong_mau_co_the)
    )

    print(
        "Tổng ứng viên được lấy mẫu dự kiến:",
        tong_mau
    )

    print(
        "Tổng cặp ứng viên dự kiến:",
        tong_ung_vien
    )

    print(
        "Trung bình ứng viên/người dùng:",
        round(
            tong_ung_vien / len(gt_df),
            2
        )
    )

    print(
        "Ứng viên nhiều nhất của một người dùng:",
        max(so_ung_vien_moi_nguoi)
    )

    # 5. Kiểm tra toàn vẹn
    assert tong_gt == so_gt_ky_vong

    assert (
        so_nguoi_du_999
        + so_nguoi_khong_du_999
        == len(gt_df)
    )

    assert so_nguoi_khong_du_999 == 0

    assert tong_mau == (
        SO_MAU * len(gt_df)
    )

    assert tong_ung_vien == tong_dong_ky_vong

    print("Kiểm tra quy mô lấy mẫu: ĐẠT")


# 6. Validation
kiem_toan_quy_mo(
    ten="validation",
    moc=pd.Timestamp(
        "2010-06-25 05:57:57",
        tz="UTC"
    ),
    lich_su=lich_su_val,
    so_nguoi_ky_vong=6666,
    so_gt_ky_vong=25648,
    tong_dong_ky_vong=6684982
)

# 7. Test
kiem_toan_quy_mo(
    ten="test",
    moc=pd.Timestamp(
        "2013-02-14 19:11:31",
        tz="UTC"
    ),
    lich_su=lich_su_test,
    so_nguoi_ky_vong=3138,
    so_gt_ky_vong=14144,
    tong_dong_ky_vong=3149006
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 10.2 =====")
print("Quy mô tập ứng viên dự kiến: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 76
import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# BƯỚC 10.3 – TẠO TẬP ỨNG VIÊN CHUNG
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

SO_MAU = 999
HAT_GIONG = 42

# 1. Đọc danh mục công thức
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"],
    low_memory=False
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="coerce",
    utc=True
)

# 2. Đọc lịch sử và Ground Truth
train = pd.read_csv(thu_muc / "train.csv", low_memory=False)
validation = pd.read_csv(
    thu_muc / "validation.csv",
    low_memory=False
)

gt_val = pd.read_csv(
    thu_muc / "ground_truth_validation.csv",
    low_memory=False
)

gt_test = pd.read_csv(
    thu_muc / "ground_truth_test.csv",
    low_memory=False
)

# 3. Mốc thời gian
moc_val = pd.Timestamp("2010-06-25 05:57:57", tz="UTC")
moc_test = pd.Timestamp("2013-02-14 19:11:31", tz="UTC")

# 4. Hàm xây dựng lịch sử dưới dạng tập hợp
def tao_lich_su(df):
    return (
        df.groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(lambda x: set(x))
        .to_dict()
    )

lich_su_val = tao_lich_su(train)

lich_su_test = tao_lich_su(
    pd.concat([train, validation], ignore_index=True)
)

# 5. Hàm tạo ứng viên và ghi trực tiếp ra CSV
def tao_tap_ung_vien(ten, ground_truth, lich_su, moc, seed):

    rng = np.random.default_rng(seed)

    danh_muc = set(
        cong_thuc.loc[
            cong_thuc["ngay_dang"] <= moc,
            "ma_cong_thuc"
        ].astype(int)
    )

    duong_dan = thu_muc / f"ung_vien_{ten}.csv"

    tong_dong = 0
    tong_duong = 0
    so_nguoi_dung = 0

    # Ghi file mới, không nối vào file cũ
    with open(duong_dan, "x", encoding="utf-8-sig", newline="") as f:

        f.write("ma_nguoi_dung,ma_cong_thuc,nhan_danh_gia\n")

        for dong in ground_truth.itertuples(index=False):

            nguoi_dung = int(dong.ma_nguoi_dung)

            gt = set(
                int(ma)
                for ma in json.loads(dong.cong_thuc_ground_truth)
            )

            da_tuong_tac = lich_su.get(nguoi_dung, set())

            # Kiểm tra Ground Truth
            assert gt.issubset(danh_muc)
            assert gt.isdisjoint(da_tuong_tac)

            # Công thức có thể lấy mẫu
            tap_lay_mau = np.array(
                sorted(danh_muc - da_tuong_tac - gt),
                dtype=np.int64
            )

            so_mau_thuc_te = min(SO_MAU, len(tap_lay_mau))

            mau = rng.choice(
                tap_lay_mau,
                size=so_mau_thuc_te,
                replace=False
            )

            # Ghi Ground Truth với nhãn 1
            for ma in sorted(gt):
                f.write(f"{nguoi_dung},{ma},1\n")

            # Ghi ứng viên chưa quan sát với nhãn 0
            for ma in mau:
                f.write(f"{nguoi_dung},{int(ma)},0\n")

            tong_dong += len(gt) + len(mau)
            tong_duong += len(gt)
            so_nguoi_dung += 1

            if so_nguoi_dung % 1000 == 0:
                print(
                    f"{ten}: Đã xử lý {so_nguoi_dung:,} người dùng"
                )

    print(f"\n===== ỨNG VIÊN {ten.upper()} =====")
    print("Người dùng:", so_nguoi_dung)
    print("Tổng cặp ứng viên:", tong_dong)
    print("Nhãn 1 (Ground Truth):", tong_duong)
    print("Nhãn 0 (chưa quan sát):", tong_dong - tong_duong)
    print("Đã lưu:", duong_dan)

    return duong_dan



# ==================================================
# 6–7. KIỂM TRA VÀ TẠO FILE ỨNG VIÊN AN TOÀN
# KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI
# ==================================================

duong_dan_ung_vien_val = (
    thu_muc / "ung_vien_validation.csv"
)

duong_dan_ung_vien_test = (
    thu_muc / "ung_vien_test.csv"
)

# Validation
if duong_dan_ung_vien_val.exists():
    print(
        "ung_vien_validation.csv đã tồn tại. "
        "Không ghi đè."
    )
else:
    duong_dan_ung_vien_val = tao_tap_ung_vien(
        "validation",
        gt_val,
        lich_su_val,
        moc_val,
        HAT_GIONG
    )

# Test
if duong_dan_ung_vien_test.exists():
    print(
        "ung_vien_test.csv đã tồn tại. "
        "Không ghi đè."
    )
else:
    duong_dan_ung_vien_test = tao_tap_ung_vien(
        "test",
        gt_test,
        lich_su_test,
        moc_test,
        HAT_GIONG
    )

# Kiểm tra hai file
assert duong_dan_ung_vien_val.exists()
assert duong_dan_ung_vien_test.exists()

print("\n===== HOÀN THÀNH BƯỚC 10 =====")
print("Hai file ứng viên: ĐẠT")
print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")



#### CELL 77

# ==================================================
# KIỂM TOÁN BƯỚC 10.3 – CẤU TRÚC FILE ỨNG VIÊN
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd
import json
from pathlib import Path
from collections import defaultdict

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

SO_MAU = 999
KICH_THUOC_KHOI = 200_000

def kiem_toan_file_ung_vien(
    ten,
    so_nguoi_ky_vong,
    so_gt_ky_vong,
    so_dong_ky_vong
):

    duong_dan = THU_MUC / f"ung_vien_{ten}.csv"
    duong_dan_gt = THU_MUC / f"ground_truth_{ten}.csv"

    assert duong_dan.exists(), (
        f"Không tìm thấy file: {duong_dan}"
    )

    assert duong_dan_gt.exists(), (
        f"Không tìm thấy file: {duong_dan_gt}"
    )

    # 1. Đọc Ground Truth tham chiếu
    gt_df = pd.read_csv(
        duong_dan_gt,
        low_memory=False
    )

    gt_theo_nguoi = {
        int(dong.ma_nguoi_dung): set(
            int(ma) for ma in json.loads(
                dong.cong_thuc_ground_truth
            )
        )
        for dong in gt_df.itertuples(index=False)
    }

    assert len(gt_theo_nguoi) == so_nguoi_ky_vong

    cap_gt_ky_vong = {
        (u, ma)
        for u, ds in gt_theo_nguoi.items()
        for ma in ds
    }

    assert len(cap_gt_ky_vong) == so_gt_ky_vong

    # 2. Biến thống kê
    tong_dong = 0
    tong_nhan_1 = 0
    tong_nhan_0 = 0
    so_khoi = 0

    # Mỗi người dùng: [số nhãn 0, số nhãn 1]
    thong_ke_nguoi = defaultdict(
        lambda: [0, 0]
    )

    cap_gt_da_gap = set()

    # 3. Đọc file ứng viên theo khối
    for khoi in pd.read_csv(
        duong_dan,
        chunksize=KICH_THUOC_KHOI,
        dtype={
            "ma_nguoi_dung": "int64",
            "ma_cong_thuc": "int64",
            "nhan_danh_gia": "int8"
        }
    ):

        so_khoi += 1

        assert set(khoi.columns) == {
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "nhan_danh_gia"
        }

        assert not khoi.isna().any().any()

        assert khoi["nhan_danh_gia"].isin(
            [0, 1]
        ).all()

        assert khoi["ma_nguoi_dung"].isin(
            gt_theo_nguoi.keys()
        ).all()

        # 4. Thống kê từng nhãn
        tong_dong += len(khoi)

        nhan_1 = khoi.loc[
            khoi["nhan_danh_gia"] == 1,
            ["ma_nguoi_dung", "ma_cong_thuc"]
        ]

        tong_nhan_1 += len(nhan_1)
        tong_nhan_0 += (
            len(khoi) - len(nhan_1)
        )

        # 5. Kiểm tra từng cặp Ground Truth nhãn 1
        for u, ma in nhan_1.itertuples(
            index=False,
            name=None
        ):

            u = int(u)
            ma = int(ma)

            cap = (u, ma)

            assert cap in cap_gt_ky_vong, (
                f"Nhãn 1 không thuộc Ground Truth: {cap}"
            )

            assert cap not in cap_gt_da_gap, (
                f"Trùng cặp Ground Truth: {cap}"
            )

            cap_gt_da_gap.add(cap)

        # 6. Đếm nhãn theo từng người dùng
        dem = khoi.groupby(
            ["ma_nguoi_dung", "nhan_danh_gia"]
        ).size()

        for (u, nhan), so_luong in dem.items():

            u = int(u)
            nhan = int(nhan)

            thong_ke_nguoi[u][nhan] += int(
                so_luong
            )

    # 7. Kiểm tra tổng thể
    so_nguoi_thuc_te = len(thong_ke_nguoi)

    nguoi_thieu_mau = []
    nguoi_sai_ground_truth = []

    for u, ds_gt in gt_theo_nguoi.items():

        so_nhan_0, so_nhan_1 = (
            thong_ke_nguoi[u]
        )

        if so_nhan_0 != SO_MAU:
            nguoi_thieu_mau.append(u)

        if so_nhan_1 != len(ds_gt):
            nguoi_sai_ground_truth.append(u)

    cap_gt_thieu = (
        cap_gt_ky_vong - cap_gt_da_gap
    )

    # 8. In kết quả
    print(f"\n===== ỨNG VIÊN {ten.upper()} =====")

    print("Số khối đã đọc:", so_khoi)

    print("Tổng cặp ứng viên:", tong_dong)

    print("Số người dùng:", so_nguoi_thuc_te)

    print("Nhãn 1 (Ground Truth):", tong_nhan_1)

    print("Nhãn 0 (lấy mẫu):", tong_nhan_0)

    print(
        "Người dùng không đúng 999 nhãn 0:",
        len(nguoi_thieu_mau)
    )

    print(
        "Người dùng sai số lượng nhãn 1:",
        len(nguoi_sai_ground_truth)
    )

    print(
        "Cặp Ground Truth bị thiếu:",
        len(cap_gt_thieu)
    )

    # 9. Các kiểm tra bắt buộc
    assert so_nguoi_thuc_te == so_nguoi_ky_vong
    assert tong_dong == so_dong_ky_vong

    assert tong_nhan_1 == so_gt_ky_vong
    assert tong_nhan_0 == (
        so_nguoi_ky_vong * SO_MAU
    )

    assert len(nguoi_thieu_mau) == 0
    assert len(nguoi_sai_ground_truth) == 0

    assert len(cap_gt_thieu) == 0
    assert cap_gt_da_gap == cap_gt_ky_vong

    print("Quy mô ứng viên: KHỚP")
    print("Bao phủ Ground Truth: 100%")
    print("Kiểm tra cấu trúc: ĐẠT")


# 10. Validation
kiem_toan_file_ung_vien(
    ten="validation",
    so_nguoi_ky_vong=6666,
    so_gt_ky_vong=25648,
    so_dong_ky_vong=6684982
)

# 11. Test
kiem_toan_file_ung_vien(
    ten="test",
    so_nguoi_ky_vong=3138,
    so_gt_ky_vong=14144,
    so_dong_ky_vong=3149006
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 10.3 =====")
print("Hai file ứng viên: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 79
import pandas as pd
import json
from pathlib import Path

# ==========================================
# BƯỚC 10.4 – KIỂM TRA TÍNH TOÀN VẸN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu tham chiếu
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"],
    low_memory=False
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="coerce",
    utc=True
)

train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=["ma_nguoi_dung", "ma_cong_thuc"],
    low_memory=False
)

validation = pd.read_csv(
    thu_muc / "validation.csv",
    usecols=["ma_nguoi_dung", "ma_cong_thuc"],
    low_memory=False
)

def tao_lich_su(df):
    return (
        df.groupby("ma_nguoi_dung")["ma_cong_thuc"]
        .agg(set)
        .to_dict()
    )

lich_su_val = tao_lich_su(train)

lich_su_test = tao_lich_su(
    pd.concat([train, validation], ignore_index=True)
)

# 2. Hàm kiểm tra từng tập ứng viên
def kiem_tra_ung_vien(
    ten, moc, lich_su, so_dong_du_kien, so_gt_du_kien
):

    duong_dan = thu_muc / f"ung_vien_{ten}.csv"

    gt_df = pd.read_csv(
        thu_muc / f"ground_truth_{ten}.csv",
        low_memory=False
    )

    gt_theo_nguoi_dung = {
        int(dong.ma_nguoi_dung): set(
            json.loads(dong.cong_thuc_ground_truth)
        )
        for dong in gt_df.itertuples(index=False)
    }

    danh_muc = set(
        cong_thuc.loc[
            cong_thuc["ngay_dang"] <= moc,
            "ma_cong_thuc"
        ]
    )

    tong_dong = 0
    tong_gt = 0
    cap_da_gap = set()
    gt_da_gap = set()
    nguoi_dung_da_gap = set()

    for khoi in pd.read_csv(
        duong_dan,
        chunksize=200_000
    ):

        assert khoi["nhan_danh_gia"].isin([0, 1]).all()

        for dong in khoi.itertuples(index=False):

            u = int(dong.ma_nguoi_dung)
            i = int(dong.ma_cong_thuc)
            nhan = int(dong.nhan_danh_gia)

            cap = (u, i)

            # Không trùng cặp
            assert cap not in cap_da_gap
            cap_da_gap.add(cap)

            # Người dùng phải có Ground Truth
            assert u in gt_theo_nguoi_dung

            # Công thức có sẵn tại thời điểm dự đoán
            assert i in danh_muc

            # Không thuộc lịch sử
            assert i not in lich_su.get(u, set())

            # Nhãn phải khớp Ground Truth
            la_gt = i in gt_theo_nguoi_dung[u]
            assert nhan == int(la_gt)

            if nhan == 1:
                gt_da_gap.add(cap)
                tong_gt += 1

            nguoi_dung_da_gap.add(u)

        tong_dong += len(khoi)

    # 3. Kiểm tra tổng thể
    assert tong_dong == so_dong_du_kien
    assert tong_gt == so_gt_du_kien
    assert len(nguoi_dung_da_gap) == len(gt_theo_nguoi_dung)

    tong_gt_thuc = sum(
        len(ds) for ds in gt_theo_nguoi_dung.values()
    )

    assert len(gt_da_gap) == tong_gt_thuc

    print(f"\n===== KIỂM TRA {ten.upper()} =====")
    print("Tổng cặp ứng viên:", tong_dong)
    print("Người dùng:", len(nguoi_dung_da_gap))
    print("Ground Truth được giữ:", tong_gt)
    print("Cặp trùng lặp:", tong_dong - len(cap_da_gap))
    print("Kiểm tra toàn vẹn: ĐẠT")


# 4. Kiểm tra Validation
kiem_tra_ung_vien(
    ten="validation",
    moc=pd.Timestamp("2010-06-25 05:57:57", tz="UTC"),
    lich_su=lich_su_val,
    so_dong_du_kien=6_684_982,
    so_gt_du_kien=25_648
)

# 5. Kiểm tra Test
kiem_tra_ung_vien(
    ten="test",
    moc=pd.Timestamp("2013-02-14 19:11:31", tz="UTC"),
    lich_su=lich_su_test,
    so_dong_du_kien=3_149_006,
    so_gt_du_kien=14_144
)

print("\n===== HOÀN THÀNH BƯỚC 10 =====")


#### CELL 80

# ==================================================
# KIỂM TOÁN 10.4A – TRUY VẾT ỨNG VIÊN TRÙNG LỊCH SỬ
# CHỈ ĐỌC – KHÔNG THAY ĐỔI / GHI ĐÈ FILE
# ==================================================

import pandas as pd
import json
from pathlib import Path
from datetime import datetime

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

MA_NGUOI_DUNG = 8688
MA_CONG_THUC = 135665

file_train = THU_MUC / "train.csv"
file_ung_vien = THU_MUC / "ung_vien_validation.csv"
file_gt = THU_MUC / "ground_truth_validation.csv"

for duong_dan in [file_train, file_ung_vien, file_gt]:
    assert duong_dan.exists(), (
        f"Không tìm thấy: {duong_dan}"
    )

# ==================================================
# 1. ĐỌC LỊCH SỬ CỦA NGƯỜI DÙNG 8688
# ==================================================

cac_dong_train = []

for khoi in pd.read_csv(
    file_train,
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    chunksize=200_000
):

    loc = khoi.loc[
        khoi["ma_nguoi_dung"] == MA_NGUOI_DUNG
    ]

    if not loc.empty:
        cac_dong_train.append(loc.copy())

assert cac_dong_train, (
    "Không tìm thấy người dùng trong Train"
)

train_u = pd.concat(
    cac_dong_train,
    ignore_index=True
)

lich_su_u = set(
    train_u["ma_cong_thuc"].astype(int)
)

# ==================================================
# 2. ĐỌC ỨNG VIÊN CỦA NGƯỜI DÙNG 8688
# ==================================================

cac_dong_ung_vien = []

for khoi in pd.read_csv(
    file_ung_vien,
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ],
    chunksize=200_000
):

    loc = khoi.loc[
        khoi["ma_nguoi_dung"] == MA_NGUOI_DUNG
    ]

    if not loc.empty:
        cac_dong_ung_vien.append(loc.copy())

assert cac_dong_ung_vien, (
    "Không tìm thấy người dùng trong ứng viên"
)

ung_vien_u = pd.concat(
    cac_dong_ung_vien,
    ignore_index=True
)

# ==================================================
# 3. ĐỌC GROUND TRUTH CỦA NGƯỜI DÙNG
# ==================================================

gt_df = pd.read_csv(file_gt)

dong_gt = gt_df.loc[
    gt_df["ma_nguoi_dung"] == MA_NGUOI_DUNG
]

assert len(dong_gt) == 1

ground_truth_u = set(
    int(ma)
    for ma in json.loads(
        dong_gt.iloc[0]["cong_thuc_ground_truth"]
    )
)

# ==================================================
# 4. ĐỐI CHIẾU LỊCH SỬ VÀ ỨNG VIÊN
# ==================================================

ung_vien_set = set(
    ung_vien_u["ma_cong_thuc"].astype(int)
)

trung_lich_su = (
    lich_su_u & ung_vien_set
)

dong_ung_vien_trung = ung_vien_u.loc[
    ung_vien_u["ma_cong_thuc"].isin(
        trung_lich_su
    )
].sort_values("ma_cong_thuc")

dong_train_cu_the = train_u.loc[
    train_u["ma_cong_thuc"] == MA_CONG_THUC
].copy()

dong_ung_vien_cu_the = ung_vien_u.loc[
    ung_vien_u["ma_cong_thuc"] == MA_CONG_THUC
].copy()

# ==================================================
# 5. HIỂN THỊ KẾT QUẢ
# ==================================================

print("===== TRUY VẾT NGƯỜI DÙNG 8688 =====")

print("Tổng tương tác Train:", len(train_u))
print("Công thức duy nhất trong Train:", len(lich_su_u))

print("Tổng ứng viên:", len(ung_vien_u))

print(
    "Cặp ứng viên trùng trong cùng người dùng:",
    ung_vien_u["ma_cong_thuc"].duplicated().sum()
)

print(
    "Số công thức ứng viên trùng lịch sử:",
    len(trung_lich_su)
)

print(
    "Danh sách mã trùng (tối đa 20):",
    sorted(trung_lich_su)[:20]
)

print("\n===== KIỂM TRA CÔNG THỨC 135665 =====")

print(
    "Có trong lịch sử Train:",
    MA_CONG_THUC in lich_su_u
)

print(
    "Có trong file ứng viên:",
    MA_CONG_THUC in ung_vien_set
)

print(
    "Có trong Ground Truth:",
    MA_CONG_THUC in ground_truth_u
)

print("\nTương tác trong Train:")

if dong_train_cu_the.empty:
    print("Không có")
else:
    print(
        dong_train_cu_the.to_string(index=False)
    )

print("\nDòng tương ứng trong file ứng viên:")

if dong_ung_vien_cu_the.empty:
    print("Không có")
else:
    print(
        dong_ung_vien_cu_the.to_string(index=False)
    )

print("\n===== CÁC ỨNG VIÊN TRÙNG LỊCH SỬ =====")

if dong_ung_vien_trung.empty:
    print("Không có")
else:
    print(
        dong_ung_vien_trung.head(20).to_string(
            index=False
        )
    )

# ==================================================
# 6. THỜI GIAN CHỈNH SỬA CỦA CÁC FILE
# ==================================================

print("\n===== THỜI GIAN CHỈNH SỬA FILE =====")

for duong_dan in [
    file_train,
    file_gt,
    file_ung_vien
]:

    thoi_gian = datetime.fromtimestamp(
        duong_dan.stat().st_mtime
    )

    print(
        duong_dan.name,
        ":",
        thoi_gian.strftime("%Y-%m-%d %H:%M:%S")
    )

print("\n===== HOÀN THÀNH TRUY VẾT 10.4A =====")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 81

# ==================================================
# KIỂM TOÁN BƯỚC 10.4 – TÍNH TOÀN VẸN ỨNG VIÊN
# CHỈ ĐỌC – KHÔNG THAY ĐỔI HAY GHI FILE
# ==================================================

import csv
import json
import pandas as pd
from pathlib import Path
from collections import defaultdict

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

SO_MAU = 999

# 1. Đọc danh mục công thức sạch
cong_thuc_kt = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc_kt["ngay_dang"] = pd.to_datetime(
    cong_thuc_kt["ngay_dang"],
    errors="raise",
    utc=True
)

assert cong_thuc_kt["ma_cong_thuc"].is_unique
assert cong_thuc_kt["ngay_dang"].notna().all()

# 2. Đọc lịch sử trước dự đoán
cot_ls = ["ma_nguoi_dung", "ma_cong_thuc"]

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot_ls
)

validation_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_ls
)

def tao_lich_su_kt(df):

    ket_qua = defaultdict(set)

    # Bắt buộc chọn đúng thứ tự cột
    du_lieu = df[
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ]

    for u, i in du_lieu.itertuples(
        index=False,
        name=None
    ):
        ket_qua[int(u)].add(int(i))

    return ket_qua

lich_su_val_kt = tao_lich_su_kt(train_kt)

lich_su_test_kt = tao_lich_su_kt(
    pd.concat(
        [train_kt, validation_kt],
        ignore_index=True
    )
)

# 3. Hàm kiểm tra một người dùng
def kiem_tra_nhom_nguoi_dung(
    u, da_gap, so_0, so_1, gt_theo_nguoi
):

    assert so_0 == SO_MAU, (
        f"Người dùng {u}: nhãn 0 = {so_0}"
    )

    assert so_1 == len(gt_theo_nguoi[u]), (
        f"Người dùng {u}: sai số Ground Truth"
    )

    assert gt_theo_nguoi[u].issubset(da_gap), (
        f"Người dùng {u}: thiếu Ground Truth"
    )

    assert len(da_gap) == so_0 + so_1, (
        f"Người dùng {u}: trùng công thức"
    )


# 4. Hàm kiểm toán file ứng viên
def kiem_toan_ung_vien_10_4(
    ten,
    moc,
    lich_su,
    so_nguoi_ky_vong,
    so_gt_ky_vong,
    so_dong_ky_vong
):

    # Danh mục tại mốc dự đoán
    danh_muc = set(
        cong_thuc_kt.loc[
            cong_thuc_kt["ngay_dang"] <= moc,
            "ma_cong_thuc"
        ].astype(int)
    )

    # Ground Truth tham chiếu
    gt_df = pd.read_csv(
        THU_MUC / f"ground_truth_{ten}.csv"
    )

    gt_theo_nguoi = {}

    for dong in gt_df.itertuples(index=False):

        u = int(dong.ma_nguoi_dung)

        ds = json.loads(
            dong.cong_thuc_ground_truth
        )

        gt = set(int(i) for i in ds)

        assert len(gt) == len(ds)
        assert len(gt) == int(
            dong.so_cong_thuc_ground_truth
        )

        assert u not in gt_theo_nguoi

        gt_theo_nguoi[u] = gt

    assert len(gt_theo_nguoi) == so_nguoi_ky_vong

    # Đọc file ứng viên tuần tự
    duong_dan = THU_MUC / f"ung_vien_{ten}.csv"

    assert duong_dan.exists()

    tong_dong = 0
    tong_nhan_0 = 0
    tong_nhan_1 = 0

    # Chỉ lưu các công thức của người dùng hiện tại
    nguoi_hien_tai = None
    cong_thuc_da_gap = set()
    gt_hien_tai = set()
    ls_hien_tai = set()

    so_0 = 0
    so_1 = 0

    nguoi_da_kiem_tra = set()

    with open(
        duong_dan,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as f:

        reader = csv.reader(f)

        header = next(reader)

        assert header == [
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "nhan_danh_gia"
        ]

        for so_dong_csv, row in enumerate(
            reader,
            start=2
        ):

            assert len(row) == 3

            u = int(row[0])
            i = int(row[1])
            nhan = int(row[2])

            assert nhan in (0, 1)

            # Khi gặp người dùng mới
            if u != nguoi_hien_tai:

                # Kiểm tra hoàn chỉnh người dùng cũ
                if nguoi_hien_tai is not None:

                    kiem_tra_nhom_nguoi_dung(
                        nguoi_hien_tai,
                        cong_thuc_da_gap,
                        so_0,
                        so_1,
                        gt_theo_nguoi
                    )

                    nguoi_da_kiem_tra.add(
                        nguoi_hien_tai
                    )

                # Người dùng phải nằm trong Ground Truth
                assert u in gt_theo_nguoi

                # Mỗi người dùng chỉ xuất hiện thành
                # một nhóm liên tiếp theo mã tạo file
                assert u not in nguoi_da_kiem_tra, (
                    f"Người dùng {u} xuất hiện lại "
                    f"ở dòng {so_dong_csv}"
                )

                nguoi_hien_tai = u

                cong_thuc_da_gap = set()

                gt_hien_tai = gt_theo_nguoi[u]

                ls_hien_tai = lich_su.get(
                    u, set()
                )

                so_0 = 0
                so_1 = 0

            # 5. Không trùng cặp người dùng - công thức
            assert i not in cong_thuc_da_gap, (
                f"Trùng công thức {i}, người dùng {u}"
            )

            cong_thuc_da_gap.add(i)

            # 6. Công thức phải tồn tại tại mốc dự đoán
            assert i in danh_muc, (
                f"Công thức {i} ngoài danh mục "
                f"ở dòng {so_dong_csv}"
            )

            # 7. Không được nằm trong lịch sử
            assert i not in ls_hien_tai, (
                f"Công thức {i} đã có trong "
                f"lịch sử người dùng {u}"
            )

            # 8. Nhãn phải khớp với Ground Truth
            nhan_dung = int(
                i in gt_hien_tai
            )

            assert nhan == nhan_dung, (
                f"Sai nhãn: người dùng {u}, "
                f"công thức {i}"
            )

            # 9. Thống kê
            if nhan == 0:
                so_0 += 1
                tong_nhan_0 += 1
            else:
                so_1 += 1
                tong_nhan_1 += 1

            tong_dong += 1

    # 10. Kiểm tra người dùng cuối cùng
    assert nguoi_hien_tai is not None

    kiem_tra_nhom_nguoi_dung(
        nguoi_hien_tai,
        cong_thuc_da_gap,
        so_0,
        so_1,
        gt_theo_nguoi
    )

    nguoi_da_kiem_tra.add(
        nguoi_hien_tai
    )

    # 11. Đối chiếu tổng thể
    assert (
        nguoi_da_kiem_tra
        == set(gt_theo_nguoi)
    )

    assert tong_dong == so_dong_ky_vong

    assert tong_nhan_1 == so_gt_ky_vong

    assert tong_nhan_0 == (
        SO_MAU * so_nguoi_ky_vong
    )

    assert (
        tong_nhan_0 + tong_nhan_1
        == tong_dong
    )

    # 12. Hiển thị
    print(f"\n===== KIỂM TOÁN {ten.upper()} =====")

    print("Số người dùng:", len(nguoi_da_kiem_tra))
    print("Tổng cặp ứng viên:", tong_dong)
    print("Ứng viên nhãn 0:", tong_nhan_0)
    print("Ứng viên nhãn 1:", tong_nhan_1)

    print("Cặp người dùng - công thức trùng: 0")
    print("Công thức ngoài danh mục: 0")
    print("Công thức trùng lịch sử: 0")
    print("Ứng viên sai nhãn: 0")
    print("Người dùng sai số lượng ứng viên: 0")
    print("Ground Truth bị thiếu: 0")

    print("Kiểm tra tính toàn vẹn: ĐẠT")


# 13. Kiểm toán Validation
kiem_toan_ung_vien_10_4(
    ten="validation",
    moc=pd.Timestamp(
        "2010-06-25 05:57:57", tz="UTC"
    ),
    lich_su=lich_su_val_kt,
    so_nguoi_ky_vong=6666,
    so_gt_ky_vong=25648,
    so_dong_ky_vong=6684982
)

# 14. Kiểm toán Test
kiem_toan_ung_vien_10_4(
    ten="test",
    moc=pd.Timestamp(
        "2013-02-14 19:11:31", tz="UTC"
    ),
    lich_su=lich_su_test_kt,
    so_nguoi_ky_vong=3138,
    so_gt_ky_vong=14144,
    so_dong_ky_vong=3149006
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 10.4 =====")
print("Hai file ứng viên: ĐẠT")
print("Không phát hiện sai lệch về nhãn và lịch sử")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 82

print("===== XÁC MINH LỖI ĐẢO CỘT =====")

print(
    "Thứ tự cột Train:",
    train_kt.columns.tolist()
)

print(
    "Thứ tự cột Validation:",
    validation_kt.columns.tolist()
)

print(
    "Người dùng 8688 có trong lịch sử:",
    8688 in lich_su_val_kt
)

print(
    "Công thức 135665 trong lịch sử người dùng 8688:",
    135665 in lich_su_val_kt.get(8688, set())
)

# Đối chiếu trực tiếp với Train
lich_su_tham_chieu = set(
    train_kt.loc[
        train_kt["ma_nguoi_dung"] == 8688,
        "ma_cong_thuc"
    ].astype(int)
)

assert (
    lich_su_val_kt.get(8688, set())
    == lich_su_tham_chieu
)

assert 135665 not in lich_su_tham_chieu

print("Lịch sử từ hàm và Train: KHỚP")
print("Công thức 135665 không thuộc lịch sử: ĐẠT")
print("KHÔNG GHI ĐÈ FILE")

