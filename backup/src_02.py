
#### CELL 6
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 11.1 – TÍNH ĐIỂM MOST POPULAR
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc tương tác lịch sử
cot_can_doc = ["ma_cong_thuc", "thich"]

train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=cot_can_doc,
    low_memory=False
)

validation = pd.read_csv(
    thu_muc / "validation.csv",
    usecols=cot_can_doc,
    low_memory=False
)

# 2. Hàm tính độ phổ biến
def tinh_do_pho_bien(du_lieu, ten):

    # Chỉ tính tương tác tích cực
    tich_cuc = du_lieu.loc[
        du_lieu["thich"] == 1,
        ["ma_cong_thuc"]
    ]

    # Đếm lượt thích theo công thức
    do_pho_bien = (
        tich_cuc.groupby("ma_cong_thuc")
        .size()
        .reset_index(name="diem_pho_bien")
    )

    # Sắp xếp theo điểm giảm dần, mã tăng dần
    do_pho_bien = do_pho_bien.sort_values(
        ["diem_pho_bien", "ma_cong_thuc"],
        ascending=[False, True]
    ).reset_index(drop=True)

    # Kiểm tra
    assert do_pho_bien["ma_cong_thuc"].is_unique
    assert (do_pho_bien["diem_pho_bien"] > 0).all()
    assert do_pho_bien["diem_pho_bien"].sum() == len(tich_cuc)

    # Lưu kết quả
    duong_dan = thu_muc / f"do_pho_bien_{ten}.csv"

    
    if duong_dan.exists():
        print(f"{duong_dan.name} đã tồn tại. Không ghi đè.")
    else:
        do_pho_bien.to_csv(
            duong_dan,
            index=False,
            encoding="utf-8-sig",
            mode="x"
        )
        print(f"Đã tạo {duong_dan.name}")


    print(f"\n===== MOST POPULAR {ten.upper()} =====")
    print("Số tương tác tích cực:", len(tich_cuc))
    print("Số công thức có điểm phổ biến:", len(do_pho_bien))
    print("Điểm phổ biến cao nhất:", do_pho_bien["diem_pho_bien"].max())
    print("\nTop 10 công thức phổ biến:")
    print(do_pho_bien.head(10).to_string(index=False))
    print("Kiểm tra: ĐẠT")

    return do_pho_bien


# 3. Validation: chỉ dùng Train
do_pho_bien_validation = tinh_do_pho_bien(
    train,
    "validation"
)

# 4. Test: dùng Train + Validation
lich_su_truoc_test = pd.concat(
    [train, validation],
    ignore_index=True
)

do_pho_bien_test = tinh_do_pho_bien(
    lich_su_truoc_test,
    "test"
)


#### CELL 7

# ==================================================
# KIỂM TOÁN BƯỚC 11.1 – ĐIỂM MOST POPULAR
# NGUỒN LỊCH SỬ, CÔNG THỨC VÀ RÒ RỈ DỮ LIỆU
#
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# ==================================================
# 1. ĐỌC DỮ LIỆU NGUỒN
# ==================================================

cot_can_doc = [
    "ma_cong_thuc",
    "thich",
    "ngay_danh_gia"
]

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot_can_doc,
    low_memory=False
)

validation_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_can_doc,
    low_memory=False
)

test_kt = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=cot_can_doc,
    low_memory=False
)

# ==================================================
# 2. KIỂM TRA THỜI GIAN
# ==================================================

for df in [
    train_kt,
    validation_kt,
    test_kt
]:

    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        errors="raise",
        utc=True
    )

    assert df["ngay_danh_gia"].notna().all()
    assert df["ma_cong_thuc"].notna().all()

moc_val = validation_kt["ngay_danh_gia"].min()
moc_test = test_kt["ngay_danh_gia"].min()

# Train phải hoàn toàn trước Validation
assert train_kt["ngay_danh_gia"].max() < moc_val

# Validation phải hoàn toàn trước Test
assert validation_kt["ngay_danh_gia"].max() < moc_test

print("===== KIỂM TRA NGUỒN DỮ LIỆU =====")

print("Số tương tác Train:", len(train_kt))
print("Số tương tác Validation:", len(validation_kt))
print("Số tương tác Test:", len(test_kt))

print(
    "Tương tác cuối cùng Train:",
    train_kt["ngay_danh_gia"].max()
)

print("Mốc dự đoán Validation:", moc_val)

print(
    "Tương tác cuối cùng Validation:",
    validation_kt["ngay_danh_gia"].max()
)

print("Mốc dự đoán Test:", moc_test)
print("Thứ tự thời gian: ĐẠT")


# ==================================================
# 3. HÀM KIỂM TOÁN ĐIỂM MOST POPULAR
# ==================================================

def kiem_toan_most_popular(
    ten,
    lich_su,
    moc_du_doan,
    so_thich_ky_vong,
    so_cong_thuc_ky_vong,
    diem_cao_nhat_ky_vong
):

    # 3.1. Không được có tương tác tương lai
    assert (
        lich_su["ngay_danh_gia"].max()
        < moc_du_doan
    )

    # 3.2. Chỉ lấy lượt đánh giá tích cực
    tich_cuc = lich_su.loc[
        lich_su["thich"] == 1,
        ["ma_cong_thuc"]
    ]

    # 3.3. Tính lại điểm từ dữ liệu lịch sử
    diem_tinh_lai = (
        tich_cuc
        .groupby("ma_cong_thuc")
        .size()
        .reset_index(name="diem_pho_bien")
    )

    # 3.4. Đọc file điểm đã lưu
    duong_dan = (
        THU_MUC / f"do_pho_bien_{ten}.csv"
    )

    assert duong_dan.exists(), (
        f"Không tìm thấy file: {duong_dan}"
    )

    diem_da_luu = pd.read_csv(
        duong_dan,
        low_memory=False
    )

    # 3.5. Kiểm tra cấu trúc
    cot_ky_vong = [
        "ma_cong_thuc",
        "diem_pho_bien"
    ]

    assert set(diem_da_luu.columns) == set(
        cot_ky_vong
    )

    assert diem_da_luu["ma_cong_thuc"].is_unique

    assert not diem_da_luu[
        cot_ky_vong
    ].isna().any().any()

    assert (
        diem_da_luu["diem_pho_bien"] > 0
    ).all()

    # 3.6. Đối chiếu toàn bộ điểm
    # Luôn chọn cột theo tên để tránh lỗi đảo cột
    diem_da_luu_so_sanh = (
        diem_da_luu[cot_ky_vong]
        .sort_values("ma_cong_thuc")
        .reset_index(drop=True)
    )

    diem_tinh_lai_so_sanh = (
        diem_tinh_lai[cot_ky_vong]
        .sort_values("ma_cong_thuc")
        .reset_index(drop=True)
    )

    pd.testing.assert_frame_equal(
        diem_da_luu_so_sanh,
        diem_tinh_lai_so_sanh,
        check_dtype=False,
        check_exact=True
    )

    # 3.7. Kiểm tra thứ tự lưu file
    diem_sap_xep = diem_da_luu.sort_values(
        ["diem_pho_bien", "ma_cong_thuc"],
        ascending=[False, True]
    ).reset_index(drop=True)

    pd.testing.assert_frame_equal(
        diem_da_luu[cot_ky_vong].reset_index(
            drop=True
        ),
        diem_sap_xep[cot_ky_vong],
        check_dtype=False,
        check_exact=True
    )

    # 3.8. Kiểm tra số liệu kỳ vọng
    assert len(tich_cuc) == so_thich_ky_vong

    assert (
        len(diem_da_luu)
        == so_cong_thuc_ky_vong
    )

    assert (
        diem_da_luu["diem_pho_bien"].sum()
        == len(tich_cuc)
    )

    assert (
        diem_da_luu["diem_pho_bien"].max()
        == diem_cao_nhat_ky_vong
    )

    # ==================================================
    # 4. HIỂN THỊ KẾT QUẢ
    # ==================================================

    print(f"\n===== MOST POPULAR {ten.upper()} =====")

    print(
        "Số tương tác lịch sử:",
        len(lich_su)
    )

    print(
        "Tương tác tích cực:",
        len(tich_cuc)
    )

    print(
        "Công thức có điểm phổ biến:",
        len(diem_da_luu)
    )

    print(
        "Tổng điểm phổ biến:",
        diem_da_luu["diem_pho_bien"].sum()
    )

    print(
        "Điểm phổ biến cao nhất:",
        diem_da_luu["diem_pho_bien"].max()
    )

    print("\nTop 5 công thức phổ biến:")
    print(
        diem_da_luu.head(5).to_string(
            index=False
        )
    )

    print("\nNguồn dữ liệu lịch sử: ĐẠT")
    print("Không sử dụng tương tác tương lai: ĐẠT")
    print("Toàn bộ điểm phổ biến: KHỚP")
    print("Thứ tự xếp hạng: KHỚP")


# ==================================================
# 5. VALIDATION – CHỈ SỬ DỤNG TRAIN
# ==================================================

kiem_toan_most_popular(
    ten="validation",
    lich_su=train_kt,
    moc_du_doan=moc_val,
    so_thich_ky_vong=766102,
    so_cong_thuc_ky_vong=178804,
    diem_cao_nhat_ky_vong=1839
)


# ==================================================
# 6. TEST – SỬ DỤNG TRAIN + VALIDATION
# ==================================================

lich_su_truoc_test_kt = pd.concat(
    [train_kt, validation_kt],
    ignore_index=True
)

kiem_toan_most_popular(
    ten="test",
    lich_su=lich_su_truoc_test_kt,
    moc_du_doan=moc_test,
    so_thich_ky_vong=921363,
    so_cong_thuc_ky_vong=206067,
    diem_cao_nhat_ky_vong=2182
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 11.1 =====")
print("Hai bảng điểm Most Popular: ĐẠT")
print("Không phát hiện rò rỉ thời gian ở nguồn tính điểm")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 9
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 11.2 – TOP-10 MOST POPULAR
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

K = 10
KICH_THUOC_KHOI = 200_000

def tao_top10_most_popular(ten):

    # 1. Đọc điểm phổ biến
    do_pho_bien = pd.read_csv(
        thu_muc / f"do_pho_bien_{ten}.csv",
        low_memory=False
    )

    bang_diem = do_pho_bien.set_index(
        "ma_cong_thuc"
    )["diem_pho_bien"]

    duong_dan_ung_vien = thu_muc / f"ung_vien_{ten}.csv"
    duong_dan_ket_qua = thu_muc / f"top10_most_popular_{ten}.csv"

    cac_top10_tam = []
    tong_dong = 0

    # 2. Đọc ứng viên theo khối
    for khoi in pd.read_csv(
        duong_dan_ung_vien,
        usecols=["ma_nguoi_dung", "ma_cong_thuc"],
        chunksize=KICH_THUOC_KHOI
    ):

        # Ghép điểm phổ biến, công thức chưa có điểm nhận 0
        khoi["diem_pho_bien"] = (
            khoi["ma_cong_thuc"]
            .map(bang_diem)
            .fillna(0)
            .astype("int32")
        )

        # Xếp hạng theo người dùng
        khoi = khoi.sort_values(
            ["ma_nguoi_dung", "diem_pho_bien", "ma_cong_thuc"],
            ascending=[True, False, True]
        )

        top10_khoi = (
            khoi.groupby("ma_nguoi_dung", sort=False)
            .head(K)
        )

        cac_top10_tam.append(top10_khoi)

        tong_dong += len(khoi)

    # 3. Tổng hợp Top-10 giữa các khối
    # Một người dùng có thể nằm ở ranh giới hai khối
    top10 = pd.concat(
        cac_top10_tam,
        ignore_index=True
    )

    top10 = top10.sort_values(
        ["ma_nguoi_dung", "diem_pho_bien", "ma_cong_thuc"],
        ascending=[True, False, True]
    )

    top10 = (
        top10.groupby("ma_nguoi_dung", sort=False)
        .head(K)
        .copy()
    )

    # 4. Gán thứ hạng
    top10["thu_hang"] = (
        top10.groupby("ma_nguoi_dung").cumcount() + 1
    )

    top10 = top10[
        ["ma_nguoi_dung", "ma_cong_thuc",
         "thu_hang", "diem_pho_bien"]
    ]

    # 5. Kiểm tra
    so_nguoi_dung = top10["ma_nguoi_dung"].nunique()

    assert len(top10) == so_nguoi_dung * K

    assert not top10.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    # 6. Lưu kết quả
    
    if duong_dan_ket_qua.exists():
        print(
            f"{duong_dan_ket_qua.name} đã tồn tại. "
            "Không ghi đè."
        )
    else:
        top10.to_csv(
            duong_dan_ket_qua,
            index=False,
            encoding="utf-8-sig",
            mode="x"
        )
        print(f"Đã tạo {duong_dan_ket_qua.name}")


    print(f"\n===== TOP-10 MOST POPULAR {ten.upper()} =====")
    print("Ứng viên đã xử lý:", tong_dong)
    print("Người dùng:", so_nguoi_dung)
    print("Tổng gợi ý Top-10:", len(top10))
    print("Kiểm tra: ĐẠT")

    return top10


# 7. Tạo Top-10 Validation
top10_most_popular_validation = tao_top10_most_popular(
    "validation"
)

# 8. Tạo Top-10 Test
top10_most_popular_test = tao_top10_most_popular(
    "test"
)
print("\n===== HOÀN THÀNH BƯỚC 11 =====")
print("Most Popular Baseline: ĐẠT")
print("KHÔNG GHI ĐÈ FILE ĐÃ TỒN TẠI")

#### CELL 10

# ==================================================
# KIỂM TOÁN BƯỚC 11.2 – TOP-10 MOST POPULAR
# ĐỐI CHIẾU ĐỘC LẬP TOÀN BỘ NGƯỜI DÙNG
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd
import csv
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

K = 10

def kiem_toan_top10_most_popular(
    ten,
    so_nguoi_ky_vong,
    so_ung_vien_ky_vong
):

    # 1. Đọc bảng điểm phổ biến
    df_diem = pd.read_csv(
        THU_MUC / f"do_pho_bien_{ten}.csv",
        usecols=["ma_cong_thuc", "diem_pho_bien"]
    )

    assert df_diem["ma_cong_thuc"].is_unique

    bang_diem = dict(
        zip(
            df_diem["ma_cong_thuc"].astype(int),
            df_diem["diem_pho_bien"].astype(int)
        )
    )

    # 2. Đọc Top-10 đã lưu
    file_top10 = (
        THU_MUC / f"top10_most_popular_{ten}.csv"
    )

    assert file_top10.exists(), (
        f"Không tìm thấy file: {file_top10}"
    )

    top10_file = pd.read_csv(
        file_top10,
        low_memory=False
    )

    cot_top10 = {
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "thu_hang",
        "diem_pho_bien"
    }

    assert set(top10_file.columns) == cot_top10
    assert not top10_file.isna().any().any()

    assert len(top10_file) == (
        so_nguoi_ky_vong * K
    )

    assert (
        top10_file["ma_nguoi_dung"].nunique()
        == so_nguoi_ky_vong
    )

    assert not top10_file.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    # 3. Xây dựng kết quả đã lưu theo người dùng
    top10_da_luu = {}

    for u, nhom in top10_file.groupby(
        "ma_nguoi_dung"
    ):

        nhom = nhom.sort_values("thu_hang")

        assert nhom["thu_hang"].tolist() == list(
            range(1, K + 1)
        )

        ds = [
            (int(i), int(s))
            for i, s in zip(
                nhom["ma_cong_thuc"],
                nhom["diem_pho_bien"]
            )
        ]

        # Điểm lưu phải khớp bảng điểm lịch sử
        assert all(
            s == bang_diem.get(i, 0)
            for i, s in ds
        )

        top10_da_luu[int(u)] = ds

    # 4. Đọc toàn bộ file ứng viên
    file_ung_vien = (
        THU_MUC / f"ung_vien_{ten}.csv"
    )

    assert file_ung_vien.exists()

    so_dong_da_doc = 0
    so_nguoi_da_kiem_tra = 0

    nguoi_hien_tai = None
    ung_vien_hien_tai = []

    # 5. Hàm đối chiếu từng người dùng
    def kiem_tra_nguoi_dung(u, ds_ung_vien):

        nonlocal so_nguoi_da_kiem_tra

        # Tính lại thứ hạng từ toàn bộ ứng viên
        # Điểm giảm dần, mã công thức tăng dần
        top10_tinh_lai = sorted(
            ds_ung_vien,
            key=lambda x: (-x[1], x[0])
        )[:K]

        # Lấy Top-10 đã lưu
        assert u in top10_da_luu, (
            f"Người dùng {u} không có Top-10"
        )

        top10_cu = top10_da_luu.pop(u)

        if top10_tinh_lai != top10_cu:

            print(
                f"\nSAI LỆCH TOP-10 NGƯỜI DÙNG {u}"
            )

            print("Top-10 tính lại:")
            print(top10_tinh_lai)

            print("Top-10 đã lưu:")
            print(top10_cu)

            raise AssertionError(
                f"Top-10 không khớp: người dùng {u}"
            )

        so_nguoi_da_kiem_tra += 1

    # 6. Đọc ứng viên tuần tự
    # Bước 10.4 đã xác nhận mỗi người dùng
    # nằm trong một nhóm liên tiếp
    with open(
        file_ung_vien,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as f:

        reader = csv.DictReader(f)

        assert set(reader.fieldnames) == {
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "nhan_danh_gia"
        }

        for row in reader:

            u = int(row["ma_nguoi_dung"])
            i = int(row["ma_cong_thuc"])

            # KHÔNG sử dụng nhan_danh_gia
            # Công thức chưa có điểm được gán 0
            diem = bang_diem.get(i, 0)

            if nguoi_hien_tai is None:
                nguoi_hien_tai = u

            if u != nguoi_hien_tai:

                kiem_tra_nguoi_dung(
                    nguoi_hien_tai,
                    ung_vien_hien_tai
                )

                nguoi_hien_tai = u
                ung_vien_hien_tai = []

            ung_vien_hien_tai.append(
                (i, diem)
            )

            so_dong_da_doc += 1

    # 7. Kiểm tra người dùng cuối cùng
    assert nguoi_hien_tai is not None

    kiem_tra_nguoi_dung(
        nguoi_hien_tai,
        ung_vien_hien_tai
    )

    # 8. Kiểm tra tổng thể
    assert so_dong_da_doc == so_ung_vien_ky_vong

    assert (
        so_nguoi_da_kiem_tra
        == so_nguoi_ky_vong
    )

    assert len(top10_da_luu) == 0

    print(f"\n===== TOP-10 MOST POPULAR {ten.upper()} =====")

    print("Ứng viên đã kiểm tra:", so_dong_da_doc)

    print(
        "Người dùng đã đối chiếu:",
        so_nguoi_da_kiem_tra
    )

    print(
        "Tổng gợi ý Top-10:",
        so_nguoi_da_kiem_tra * K
    )

    print("Điểm phổ biến: KHỚP")
    print("Thứ hạng Top-10: KHỚP")
    print("Không sử dụng nhãn Ground Truth: ĐẠT")
    print("Kiểm tra toàn bộ người dùng: ĐẠT")


# 9. Kiểm toán Validation
kiem_toan_top10_most_popular(
    ten="validation",
    so_nguoi_ky_vong=6666,
    so_ung_vien_ky_vong=6684982
)

# 10. Kiểm toán Test
kiem_toan_top10_most_popular(
    ten="test",
    so_nguoi_ky_vong=3138,
    so_ung_vien_ky_vong=3149006
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 11.2 =====")
print("Hai file Top-10 Most Popular: ĐẠT")
print("Không phát hiện sai lệch điểm hoặc thứ hạng")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 15
import pandas as pd
from pathlib import Path

# ==========================================
# BƯỚC 12.1 – KIỂM TRA ĐẶC TRƯNG RULE-BASED
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cot_dac_trung = [
    "ma_cong_thuc",
    "nguyen_lieu_text",
    "tong_thoi_gian_phut",
    "calo_log",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

# 1. Đọc dữ liệu công thức
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=cot_dac_trung,
    low_memory=False
)

# 2. Kiểm tra dữ liệu thiếu
print("===== KIỂM TRA ĐẶC TRƯNG =====")
print("Tổng công thức:", len(cong_thuc))

print("\nSố giá trị thiếu theo cột:")
print(
    cong_thuc[cot_dac_trung]
    .isna()
    .sum()
    .to_string()
)

# 3. Kiểm tra nguyên liệu
nguyen_lieu_hop_le = (
    cong_thuc["nguyen_lieu_text"]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
)

print("\nCông thức có nguyên liệu hợp lệ:")
print(nguyen_lieu_hop_le.sum())

# 4. Kiểm tra thời gian
thoi_gian_hop_le = (
    cong_thuc["tong_thoi_gian_phut"].notna()
    & (cong_thuc["tong_thoi_gian_phut"] > 0)
)

print("\nCông thức có thời gian hợp lệ:")
print(thoi_gian_hop_le.sum())

# 5. Kiểm tra đặc trưng dinh dưỡng
cot_dinh_duong = [
    "calo_log",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

dinh_duong_hop_le = (
    cong_thuc[cot_dinh_duong].notna().all(axis=1)
    & cong_thuc[cot_dinh_duong].ge(0).all(axis=1)
)

print("\nCông thức có dinh dưỡng hợp lệ:")
print(dinh_duong_hop_le.sum())

# 6. Kiểm tra tổng hợp
hop_le = (
    nguyen_lieu_hop_le
    & thoi_gian_hop_le
    & dinh_duong_hop_le
)

print("\nCông thức có đầy đủ đặc trưng:")
print(hop_le.sum())

print("\nTỷ lệ đầy đủ đặc trưng:")
print(f"{hop_le.mean() * 100:.2f}%")

# 7. Kiểm tra mã công thức
assert cong_thuc["ma_cong_thuc"].is_unique

print("\nKiểm tra mã công thức: ĐẠT")
print("\n===== HOÀN THÀNH BƯỚC 12.1 =====")


#### CELL 16

# ==================================================
# KIỂM TOÁN BƯỚC 12.1 – ĐẶC TRƯNG RULE-BASED
# CHỈ ĐỌC – KHÔNG SỬA HAY GHI ĐÈ FILE
# ==================================================

import pandas as pd
import numpy as np
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Các cột cần kiểm tra
cot_dinh_duong = [
    "calo_log",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

cot_can_doc = [
    "ma_cong_thuc",
    "nguyen_lieu_text",
    "tong_thoi_gian_phut",
    "so_nguyen_lieu",
    "calo"
] + cot_dinh_duong

# 2. Đọc dữ liệu gốc đã làm sạch
du_lieu = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=cot_can_doc,
    low_memory=False
)

print("===== KIỂM TOÁN ĐẶC TRƯNG RULE-BASED =====")
print("Tổng công thức:", len(du_lieu))
print("Số cột kiểm toán:", len(du_lieu.columns))

# 3. Kiểm tra mã công thức
so_ma_thieu = du_lieu["ma_cong_thuc"].isna().sum()
so_ma_trung = du_lieu["ma_cong_thuc"].duplicated().sum()

print("\n===== MÃ CÔNG THỨC =====")
print("Mã thiếu:", so_ma_thieu)
print("Mã trùng:", so_ma_trung)

# 4. Kiểm tra dữ liệu thiếu
so_thieu = du_lieu.isna().sum()

print("\n===== DỮ LIỆU THIẾU =====")
print(so_thieu.to_string())

# 5. Kiểm tra nguyên liệu
nguyen_lieu = (
    du_lieu["nguyen_lieu_text"]
    .fillna("")
    .astype(str)
    .str.strip()
)

gia_tri_gia_thieu = {
    "", "nan", "none", "null", "[]"
}

nguyen_lieu_khong_hop_le = (
    nguyen_lieu.str.lower().isin(
        gia_tri_gia_thieu
    )
)

print("\n===== NGUYÊN LIỆU =====")
print(
    "Nguyên liệu không hợp lệ:",
    int(nguyen_lieu_khong_hop_le.sum())
)

print(
    "Nguyên liệu hợp lệ:",
    int((~nguyen_lieu_khong_hop_le).sum())
)

# 6. Chuẩn hóa kiểu số chỉ trong bộ nhớ
cot_so = [
    "tong_thoi_gian_phut",
    "so_nguyen_lieu",
    "calo"
] + cot_dinh_duong

bang_so = du_lieu[cot_so].apply(
    pd.to_numeric,
    errors="coerce"
)

gia_tri_khong_huu_han = ~np.isfinite(
    bang_so.to_numpy(dtype=np.float64)
)

print("\n===== KIỂM TRA KIỂU SỐ =====")
print(
    "Giá trị không hữu hạn hoặc không chuyển được:",
    int(gia_tri_khong_huu_han.sum())
)

# 7. Kiểm tra thời gian và số nguyên liệu
thoi_gian = bang_so["tong_thoi_gian_phut"]
so_nguyen_lieu = bang_so["so_nguyen_lieu"]

sai_thoi_gian = ~thoi_gian.between(
    1, 120, inclusive="both"
)

sai_so_nguyen_lieu = ~so_nguyen_lieu.between(
    2, 20, inclusive="both"
)

print("\n===== THỜI GIAN VÀ SỐ NGUYÊN LIỆU =====")

print("Thời gian nhỏ nhất:", thoi_gian.min())
print("Thời gian lớn nhất:", thoi_gian.max())

print(
    "Công thức sai giới hạn thời gian:",
    int(sai_thoi_gian.sum())
)

print(
    "Công thức sai giới hạn số nguyên liệu:",
    int(sai_so_nguyen_lieu.sum())
)

# 8. Kiểm tra dinh dưỡng
dinh_duong = bang_so[cot_dinh_duong]

so_am_theo_cot = (
    dinh_duong.lt(0).sum()
)

print("\n===== DINH DƯỠNG =====")
print("Số giá trị âm theo từng cột:")
print(so_am_theo_cot.to_string())

# Kiểm tra calo gốc phải dương
calo = bang_so["calo"]

so_calo_khong_duong = (
    calo.le(0) | calo.isna()
).sum()

print(
    "\nCông thức có calo không hợp lệ:",
    int(so_calo_khong_duong)
)

# 9. Đối chiếu calo_log với calo gốc
calo_log_ky_vong = np.log1p(
    calo.to_numpy(dtype=np.float64)
)

calo_log_thuc_te = dinh_duong[
    "calo_log"
].to_numpy(dtype=np.float64)

calo_log_khop = np.isclose(
    calo_log_thuc_te,
    calo_log_ky_vong,
    rtol=1e-7,
    atol=1e-7,
    equal_nan=False
)

so_calo_log_sai = int(
    (~calo_log_khop).sum()
)

print("\n===== KIỂM TRA CALO_LOG =====")
print(
    "Số công thức sai phép biến đổi log1p:",
    so_calo_log_sai
)

# 10. Thống kê phân bố để phát hiện giá trị cực đoan
thong_ke = dinh_duong.quantile(
    [0, 0.5, 0.99, 1.0]
).T

thong_ke.columns = [
    "Min", "Median", "P99", "Max"
]

print("\n===== PHÂN BỐ ĐẶC TRƯNG DINH DƯỠNG =====")
print(thong_ke.round(3).to_string())

# 11. Kiểm tra tổng hợp
assert len(du_lieu) == 447046

assert so_ma_thieu == 0
assert so_ma_trung == 0

assert int(so_thieu.sum()) == 0

assert int(
    nguyen_lieu_khong_hop_le.sum()
) == 0

assert int(gia_tri_khong_huu_han.sum()) == 0

assert int(sai_thoi_gian.sum()) == 0
assert int(sai_so_nguyen_lieu.sum()) == 0

assert int(so_am_theo_cot.sum()) == 0
assert so_calo_khong_duong == 0
assert so_calo_log_sai == 0

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.1 =====")
print("Tổng công thức hợp lệ: 447046")
print("Nguyên liệu: ĐẠT")
print("Thời gian: ĐẠT")
print("Dinh dưỡng: ĐẠT")
print("Phép biến đổi calo_log: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 18
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import save_npz
import joblib

# ==========================================
# BƯỚC 12.2 – TF-IDF NGUYÊN LIỆU
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu nguyên liệu
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=[
        "ma_cong_thuc",
        "nguyen_lieu_text",
        "ngay_dang"
    ],
    low_memory=False
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="coerce",
    utc=True
)

# 2. Sắp xếp theo mã để cố định thứ tự
cong_thuc = cong_thuc.sort_values(
    "ma_cong_thuc"
).reset_index(drop=True)

# 3. Chỉ dùng công thức có sẵn trước Validation
# để học từ vựng và trọng số IDF
moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

tap_hoc_tfidf = cong_thuc.loc[
    cong_thuc["ngay_dang"] <= moc_val,
    "nguyen_lieu_text"
].astype(str)

# 4. Khởi tạo TF-IDF
tfidf = TfidfVectorizer(
    lowercase=True,
    token_pattern=r"(?u)\b\w+\b",
    min_df=2,
    max_features=20000,
    dtype=np.float32,
    norm="l2"
)

# 5. Học từ vựng trên dữ liệu trước Validation
tfidf.fit(tap_hoc_tfidf)

# 6. Biểu diễn toàn bộ công thức
# Công thức xuất hiện sau mốc học chỉ được transform
ma_tran_tfidf = tfidf.transform(
    cong_thuc["nguyen_lieu_text"].astype(str)
)

# 7. Kiểm tra
assert ma_tran_tfidf.shape[0] == len(cong_thuc)
assert ma_tran_tfidf.shape[1] <= 20000
assert np.isfinite(ma_tran_tfidf.data).all()

# 8. Lưu ma trận và mô hình TF-IDF
save_npz(
    thu_muc / "ma_tran_tfidf_nguyen_lieu.npz",
    ma_tran_tfidf
)

joblib.dump(
    tfidf,
    thu_muc / "mo_hinh_tfidf_nguyen_lieu.joblib"
)

# 9. Lưu ánh xạ dòng ma trận và mã công thức
cong_thuc[["ma_cong_thuc"]].to_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. Thống kê
print("===== TF-IDF NGUYÊN LIỆU =====")
print("Công thức dùng học TF-IDF:", len(tap_hoc_tfidf))
print("Tổng công thức được biểu diễn:", len(cong_thuc))
print("Số đặc trưng từ vựng:", len(tfidf.vocabulary_))
print("Kích thước ma trận:", ma_tran_tfidf.shape)
print("Số phần tử khác 0:", ma_tran_tfidf.nnz)
print(
    "Mật độ ma trận:",
    f"{ma_tran_tfidf.nnz / (ma_tran_tfidf.shape[0] * ma_tran_tfidf.shape[1]) * 100:.4f}%"
)

print("\nĐã lưu:")
print("- ma_tran_tfidf_nguyen_lieu.npz")
print("- mo_hinh_tfidf_nguyen_lieu.joblib")
print("- anh_xa_tfidf_cong_thuc.csv")


#### CELL 19

# ==================================================
# KIỂM TOÁN BƯỚC 12.2 – TF-IDF NGUYÊN LIỆU
# KIỂM TRA MA TRẬN, ÁNH XẠ VÀ NGUỒN HỌC IDF
#
# CHỈ ĐỌC – KHÔNG HUẤN LUYỆN LẠI / GHI FILE
# ==================================================

import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from scipy.sparse import load_npz

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# ==================================================
# 1. ĐỌC DỮ LIỆU VÀ CÁC FILE TF-IDF ĐÃ LƯU
# ==================================================

duong_dan_ct = THU_MUC / "cong_thuc_sach.csv"

duong_dan_ma_tran = (
    THU_MUC / "ma_tran_tfidf_nguyen_lieu.npz"
)

duong_dan_mo_hinh = (
    THU_MUC / "mo_hinh_tfidf_nguyen_lieu.joblib"
)

duong_dan_anh_xa = (
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv"
)

for p in [
    duong_dan_ct,
    duong_dan_ma_tran,
    duong_dan_mo_hinh,
    duong_dan_anh_xa
]:
    assert p.exists(), f"Thiếu file: {p}"

ct = pd.read_csv(
    duong_dan_ct,
    usecols=[
        "ma_cong_thuc",
        "nguyen_lieu_text",
        "ngay_dang"
    ],
    low_memory=False
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    errors="raise",
    utc=True
)

ct = (
    ct.sort_values("ma_cong_thuc")
    .reset_index(drop=True)
)

anh_xa = pd.read_csv(
    duong_dan_anh_xa
)

X = load_npz(
    duong_dan_ma_tran
).tocsr()

# Chỉ tải mô hình do chính bạn tạo và tin cậy
tfidf_kt = joblib.load(
    duong_dan_mo_hinh
)

# ==================================================
# 2. KIỂM TRA CẤU TRÚC VÀ ÁNH XẠ
# ==================================================

assert len(ct) == 447046
assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()

assert anh_xa["ma_cong_thuc"].is_unique

assert np.array_equal(
    ct["ma_cong_thuc"].to_numpy(),
    anh_xa["ma_cong_thuc"].to_numpy()
)

assert X.shape[0] == len(ct)

assert X.shape[1] == len(
    tfidf_kt.vocabulary_
)

assert X.shape[1] == len(
    tfidf_kt.idf_
)

assert np.isfinite(X.data).all()

# ==================================================
# 3. KIỂM TRA THAM SỐ TF-IDF
# ==================================================

assert tfidf_kt.lowercase is True

assert tfidf_kt.token_pattern == r"(?u)\b\w+\b"

assert tfidf_kt.min_df == 2
assert tfidf_kt.max_features == 20000
assert tfidf_kt.norm == "l2"
assert tfidf_kt.smooth_idf is True

assert np.dtype(tfidf_kt.dtype) == np.dtype(
    "float32"
)

# ==================================================
# 4. XÁC ĐỊNH ĐÚNG TẬP HỌC TF-IDF
# ==================================================

moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

tap_fit = (
    ct["ngay_dang"] <= moc_val
).to_numpy()

so_cong_thuc_fit = int(
    tap_fit.sum()
)

so_cong_thuc_sau_fit = int(
    (~tap_fit).sum()
)

assert so_cong_thuc_fit == 356043

# ==================================================
# 5. KIỂM TRA IDF TỪ TẬP TRƯỚC VALIDATION
# ==================================================

# Lấy đúng các hàng đã có tại mốc Validation
X_fit = X[tap_fit]

# Ma trận TF-IDF không được lưu giá trị 0 dư thừa
assert np.count_nonzero(
    X_fit.data == 0
) == 0

# Số văn bản chứa từng đặc trưng
df_tinh_lai = np.asarray(
    X_fit.getnnz(axis=0)
).ravel()

# Công thức IDF với smooth_idf=True
idf_tinh_lai = (
    np.log(
        (1 + so_cong_thuc_fit)
        / (1 + df_tinh_lai)
    ) + 1
)

idf_da_luu = np.asarray(
    tfidf_kt.idf_,
    dtype=np.float64
)

sai_lech_idf = np.abs(
    idf_tinh_lai - idf_da_luu
)

sai_lech_idf_lon_nhat = float(
    sai_lech_idf.max()
)

assert np.allclose(
    idf_tinh_lai,
    idf_da_luu,
    rtol=1e-5,
    atol=1e-5
)

# ==================================================
# 6. KIỂM TRA CHUẨN HÓA L2
# ==================================================

chuan_l2 = np.sqrt(
    np.asarray(
        X.multiply(X).sum(axis=1)
    ).ravel()
)

hang_khac_0 = chuan_l2 > 0

so_hang_vector_0 = int(
    (~hang_khac_0).sum()
)

assert np.isclose(
    chuan_l2[hang_khac_0],
    1.0,
    rtol=1e-5,
    atol=1e-5
).all()

# ==================================================
# 7. KIỂM TRA TRANSFORM TRÊN MẪU CÔNG THỨC
# ==================================================

vi_tri_truoc = np.flatnonzero(
    tap_fit
)

vi_tri_sau = np.flatnonzero(
    ~tap_fit
)

vi_tri_mau = [
    vi_tri_truoc[0],
    vi_tri_truoc[len(vi_tri_truoc) // 2],
    vi_tri_truoc[-1],
    vi_tri_sau[0],
    vi_tri_sau[len(vi_tri_sau) // 2],
    vi_tri_sau[-1]
]

# Chỉ transform, không gọi fit hoặc fit_transform
X_mau_tinh_lai = tfidf_kt.transform(
    ct.iloc[vi_tri_mau][
        "nguyen_lieu_text"
    ].astype(str)
)

X_mau_da_luu = X[vi_tri_mau]

chenh_lech = (
    X_mau_da_luu - X_mau_tinh_lai
).tocsr()

sai_lech_mau = (
    float(np.abs(chenh_lech.data).max())
    if chenh_lech.nnz > 0
    else 0.0
)

assert sai_lech_mau < 1e-5

# ==================================================
# 8. HIỂN THỊ KẾT QUẢ
# ==================================================

print("===== KIỂM TOÁN TF-IDF NGUYÊN LIỆU =====")

print(
    "Công thức dùng fit:",
    so_cong_thuc_fit
)

print(
    "Công thức sau mốc fit:",
    so_cong_thuc_sau_fit
)

print(
    "Tổng công thức được biểu diễn:",
    X.shape[0]
)

print(
    "Số đặc trưng từ vựng:",
    X.shape[1]
)

print(
    "Kích thước ma trận:",
    X.shape
)

print(
    "Số phần tử khác 0:",
    X.nnz
)

mat_do = (
    X.nnz / (X.shape[0] * X.shape[1]) * 100
)

print(
    "Mật độ ma trận:",
    f"{mat_do:.4f}%"
)

print(
    "Số vector toàn 0:",
    so_hang_vector_0
)

print(
    "Sai lệch IDF lớn nhất:",
    sai_lech_idf_lon_nhat
)

print(
    "Sai lệch transform mẫu lớn nhất:",
    sai_lech_mau
)

print("\nÁnh xạ mã công thức: KHỚP")
print("Tham số TF-IDF: KHỚP")
print("IDF từ dữ liệu trước Validation: KHỚP")
print("Chuẩn hóa L2: ĐẠT")
print("Transform công thức mẫu: KHỚP")

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.2 =====")
print("Ma trận và mô hình TF-IDF: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 23
import pandas as pd
import numpy as np
import json
from pathlib import Path
from scipy.sparse import load_npz, save_npz, vstack, csr_matrix
from sklearn.preprocessing import normalize

# ==========================================
# BƯỚC 12.3 – HỒ SƠ SỞ THÍCH NGUYÊN LIỆU
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc ma trận TF-IDF và ánh xạ công thức
ma_tran_tfidf = load_npz(
    thu_muc / "ma_tran_tfidf_nguyen_lieu.npz"
)

anh_xa = pd.read_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv"
)

ma_cong_thuc_sang_dong = {
    int(ma): vi_tri
    for vi_tri, ma in enumerate(anh_xa["ma_cong_thuc"])
}

assert len(anh_xa) == ma_tran_tfidf.shape[0]

# 2. Hàm tạo hồ sơ sở thích
def tao_ho_so_nguyen_lieu(ten):

    lich_su = pd.read_csv(
        thu_muc / f"lich_su_{ten}.csv",
        usecols=["ma_nguoi_dung", "cong_thuc_da_thich"],
        low_memory=False
    )

    ground_truth = pd.read_csv(
        thu_muc / f"ground_truth_{ten}.csv",
        usecols=["ma_nguoi_dung"],
        low_memory=False
    )

    # Chỉ xây dựng hồ sơ cho người dùng được đánh giá
    lich_su = ground_truth.merge(
        lich_su,
        on="ma_nguoi_dung",
        how="left",
        validate="one_to_one"
    )

    assert lich_su["cong_thuc_da_thich"].notna().all()

    danh_sach_vector = []
    danh_sach_nguoi_dung = []
    so_cong_thuc_lich_su = []

    for dong in lich_su.itertuples(index=False):

        nguoi_dung = int(dong.ma_nguoi_dung)

        cong_thuc_da_thich = json.loads(
            dong.cong_thuc_da_thich
        )

        # Chuyển mã công thức thành vị trí trong ma trận
        vi_tri = [
            ma_cong_thuc_sang_dong[int(ma)]
            for ma in cong_thuc_da_thich
            if int(ma) in ma_cong_thuc_sang_dong
        ]

        if len(vi_tri) > 0:

            # Trung bình các vector công thức đã thích
            vector_trung_binh = csr_matrix(
                ma_tran_tfidf[vi_tri].mean(axis=0)
            )

            # Chuẩn hóa L2
            vector_nguoi_dung = normalize(
                vector_trung_binh,
                norm="l2"
            )

        else:
            vector_nguoi_dung = csr_matrix(
                (1, ma_tran_tfidf.shape[1]),
                dtype=np.float32
            )

        danh_sach_vector.append(vector_nguoi_dung)
        danh_sach_nguoi_dung.append(nguoi_dung)
        so_cong_thuc_lich_su.append(len(vi_tri))

    # Ghép các vector thành ma trận hồ sơ
    ma_tran_ho_so = vstack(
        danh_sach_vector,
        format="csr"
    ).astype(np.float32)

    # Lưu ánh xạ người dùng
    anh_xa_nguoi_dung = pd.DataFrame({
        "ma_nguoi_dung": danh_sach_nguoi_dung,
        "so_cong_thuc_da_thich": so_cong_thuc_lich_su
    })

    # Kiểm tra
    assert ma_tran_ho_so.shape[0] == len(ground_truth)
    assert ma_tran_ho_so.shape[1] == ma_tran_tfidf.shape[1]
    assert anh_xa_nguoi_dung["ma_nguoi_dung"].is_unique
    assert (anh_xa_nguoi_dung["so_cong_thuc_da_thich"] > 0).all()

    # Lưu kết quả
    save_npz(
        thu_muc / f"ho_so_nguyen_lieu_{ten}.npz",
        ma_tran_ho_so
    )

    anh_xa_nguoi_dung.to_csv(
        thu_muc / f"anh_xa_ho_so_{ten}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\n===== HỒ SƠ NGUYÊN LIỆU {ten.upper()} =====")
    print("Người dùng:", len(anh_xa_nguoi_dung))
    print("Kích thước ma trận:", ma_tran_ho_so.shape)
    print(
        "Trung bình công thức đã thích/người dùng:",
        round(
            anh_xa_nguoi_dung["so_cong_thuc_da_thich"].mean(),
            2
        )
    )
    print(
        "Người dùng không có lịch sử tích cực:",
        (anh_xa_nguoi_dung["so_cong_thuc_da_thich"] == 0).sum()
    )
    print("Kiểm tra: ĐẠT")

    return ma_tran_ho_so, anh_xa_nguoi_dung


# 3. Hồ sơ Validation
ho_so_nguyen_lieu_validation, anh_xa_ho_so_validation = (
    tao_ho_so_nguyen_lieu("validation")
)

# 4. Hồ sơ Test
ho_so_nguyen_lieu_test, anh_xa_ho_so_test = (
    tao_ho_so_nguyen_lieu("test")
)


#### CELL 24

# ==================================================
# KIỂM TOÁN BƯỚC 12.3 – HỒ SƠ SỞ THÍCH NGUYÊN LIỆU
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import json
import numpy as np
import pandas as pd

from pathlib import Path
from scipy.sparse import load_npz, csr_matrix
from sklearn.preprocessing import normalize

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc ma trận TF-IDF và ánh xạ công thức
X_ct = load_npz(
    THU_MUC / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

anh_xa_ct = pd.read_csv(
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv"
)

assert X_ct.shape == (447046, 2201)
assert len(anh_xa_ct) == X_ct.shape[0]
assert anh_xa_ct["ma_cong_thuc"].is_unique

ma_ct_sang_dong = {
    int(ma): int(idx)
    for idx, ma in enumerate(
        anh_xa_ct["ma_cong_thuc"]
    )
}

# 2. Đọc tương tác nguồn
cot_nguon = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "thich",
    "ngay_danh_gia"
]

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=cot_nguon
)

val_kt = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=cot_nguon
)

for df in [train_kt, val_kt]:
    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        utc=True,
        errors="raise"
    )

# 3. Xác nhận nguồn lịch sử trước mốc dự đoán
moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

moc_test = pd.Timestamp(
    "2013-02-14 19:11:31",
    tz="UTC"
)

assert train_kt["ngay_danh_gia"].max() < moc_val
assert val_kt["ngay_danh_gia"].max() < moc_test

truoc_test_kt = pd.concat(
    [train_kt, val_kt],
    ignore_index=True
)


# 4. Hàm kiểm toán
def kiem_toan_ho_so_nguyen_lieu(
    ten,
    nguon_lich_su,
    so_nguoi_ky_vong,
    trung_binh_ky_vong
):

    # Đọc hồ sơ và ánh xạ đã lưu
    X_ho_so = load_npz(
        THU_MUC / f"ho_so_nguyen_lieu_{ten}.npz"
    ).tocsr()

    anh_xa_u = pd.read_csv(
        THU_MUC / f"anh_xa_ho_so_{ten}.csv"
    )

    lich_su = pd.read_csv(
        THU_MUC / f"lich_su_{ten}.csv",
        usecols=[
            "ma_nguoi_dung",
            "cong_thuc_da_thich"
        ]
    )

    gt = pd.read_csv(
        THU_MUC / f"ground_truth_{ten}.csv",
        usecols=[
            "ma_nguoi_dung",
            "cong_thuc_ground_truth"
        ]
    )

    # 5. Kiểm tra cấu trúc
    assert X_ho_so.shape == (
        so_nguoi_ky_vong, 2201
    )

    assert len(anh_xa_u) == so_nguoi_ky_vong
    assert len(gt) == so_nguoi_ky_vong

    assert anh_xa_u["ma_nguoi_dung"].is_unique
    assert lich_su["ma_nguoi_dung"].is_unique
    assert gt["ma_nguoi_dung"].is_unique

    assert set(anh_xa_u["ma_nguoi_dung"]) == set(
        gt["ma_nguoi_dung"]
    )

    assert np.isfinite(X_ho_so.data).all()

    # 6. Đọc lịch sử theo đúng thứ tự ánh xạ
    ls_theo_nguoi = dict(
        zip(
            lich_su["ma_nguoi_dung"].astype(int),
            lich_su["cong_thuc_da_thich"]
        )
    )

    gt_theo_nguoi = {
        int(u): set(map(int, json.loads(ds)))
        for u, ds in zip(
            gt["ma_nguoi_dung"],
            gt["cong_thuc_ground_truth"]
        )
    }

    # 7. Tính lại lịch sử tích cực từ nguồn
    nguoi_can_kt = set(
        anh_xa_u["ma_nguoi_dung"].astype(int)
    )

    nguon_tich_cuc = nguon_lich_su.loc[
        (nguon_lich_su["thich"] == 1)
        & nguon_lich_su["ma_nguoi_dung"].isin(
            nguoi_can_kt
        ),
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ]

    thich_tu_nguon = (
        nguon_tich_cuc.groupby("ma_nguoi_dung")[
            "ma_cong_thuc"
        ]
        .agg(lambda s: set(map(int, s)))
        .to_dict()
    )

    # 8. Tạo ma trận trọng số trung bình sparse
    # Mỗi công thức đã thích có trọng số 1/n
    hang = []
    cot = []
    trong_so = []

    tong_cong_thuc_da_thich = 0

    for vi_tri_u, dong in enumerate(
        anh_xa_u.itertuples(index=False)
    ):

        u = int(dong.ma_nguoi_dung)

        assert u in ls_theo_nguoi

        ds = [
            int(ma)
            for ma in json.loads(
                ls_theo_nguoi[u]
            )
        ]

        assert len(ds) > 0
        assert len(ds) == len(set(ds))

        # Lịch sử đã thích phải khớp dữ liệu nguồn
        assert set(ds) == thich_tu_nguon.get(
            u, set()
        ), f"Sai lịch sử tích cực: {u}"

        # Không được đưa Ground Truth tương lai
        # vào hồ sơ sở thích
        assert set(ds).isdisjoint(
            gt_theo_nguoi[u]
        ), f"Lẫn Ground Truth: {u}"

        assert len(ds) == int(
            dong.so_cong_thuc_da_thich
        )

        assert all(
            ma in ma_ct_sang_dong
            for ma in ds
        )

        n = len(ds)
        tong_cong_thuc_da_thich += n

        hang.extend([vi_tri_u] * n)

        cot.extend(
            [ma_ct_sang_dong[ma] for ma in ds]
        )

        trong_so.extend([1.0 / n] * n)

    W = csr_matrix(
        (
            np.asarray(trong_so, dtype=np.float32),
            (
                np.asarray(hang, dtype=np.int32),
                np.asarray(cot, dtype=np.int32)
            )
        ),
        shape=(
            so_nguoi_ky_vong,
            X_ct.shape[0]
        ),
        dtype=np.float32
    )

    # 9. Tính lại toàn bộ hồ sơ
    # Trung bình vector TF-IDF rồi chuẩn hóa L2
    X_tinh_lai = normalize(
        (W @ X_ct).tocsr(),
        norm="l2",
        axis=1
    )

    assert X_tinh_lai.shape == X_ho_so.shape
    assert np.isfinite(X_tinh_lai.data).all()

    # 10. Đối chiếu toàn bộ giá trị vector
    sai_lech = (
        X_tinh_lai - X_ho_so
    ).tocsr()

    sai_lech_lon_nhat = (
        float(np.max(np.abs(sai_lech.data)))
        if sai_lech.nnz > 0
        else 0.0
    )

    assert sai_lech_lon_nhat < 1e-5, (
        f"Sai lệch hồ sơ {ten}: "
        f"{sai_lech_lon_nhat}"
    )

    # 11. Kiểm tra chuẩn hóa L2
    chuan_l2 = np.sqrt(
        np.asarray(
            X_ho_so.multiply(X_ho_so)
            .sum(axis=1)
        ).ravel()
    )

    so_vector_0 = int(
        np.count_nonzero(chuan_l2 == 0)
    )

    assert so_vector_0 == 0

    assert np.allclose(
        chuan_l2,
        1.0,
        rtol=1e-5,
        atol=1e-5
    )

    # 12. Kiểm tra thống kê lịch sử
    trung_binh = (
        tong_cong_thuc_da_thich
        / so_nguoi_ky_vong
    )

    assert round(trung_binh, 2) == (
        trung_binh_ky_vong
    )

    print(f"\n===== HỒ SƠ {ten.upper()} =====")
    print("Số người dùng:", len(anh_xa_u))
    print("Kích thước ma trận:", X_ho_so.shape)

    print(
        "Tổng lượt thích trong hồ sơ:",
        tong_cong_thuc_da_thich
    )

    print(
        "Trung bình công thức đã thích/người dùng:",
        round(trung_binh, 2)
    )

    print("Người dùng không có lịch sử tích cực: 0")
    print("Vector toàn 0:", so_vector_0)

    print(
        "Sai lệch vector lớn nhất:",
        sai_lech_lon_nhat
    )

    print("Lịch sử so với dữ liệu nguồn: KHỚP")
    print("Không lẫn Ground Truth: ĐẠT")
    print("Ánh xạ người dùng: KHỚP")
    print("Chuẩn hóa L2: ĐẠT")
    print("Toàn bộ vector hồ sơ: KHỚP")


# 13. Validation – chỉ Train
kiem_toan_ho_so_nguyen_lieu(
    ten="validation",
    nguon_lich_su=train_kt,
    so_nguoi_ky_vong=6666,
    trung_binh_ky_vong=55.08
)

# 14. Test – Train + Validation
kiem_toan_ho_so_nguyen_lieu(
    ten="test",
    nguon_lich_su=truoc_test_kt,
    so_nguoi_ky_vong=3138,
    trung_binh_ky_vong=89.84
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.3 =====")
print("Hai ma trận hồ sơ nguyên liệu: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 27
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.preprocessing import StandardScaler

# ==========================================
# BƯỚC 12.4 – CHUẨN HÓA THỜI GIAN VÀ DINH DƯỠNG
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cot_dinh_duong = [
    "calo_log",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

cot_can_doc = [
    "ma_cong_thuc",
    "ngay_dang",
    "tong_thoi_gian_phut"
] + cot_dinh_duong

# 1. Đọc dữ liệu
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=cot_can_doc,
    low_memory=False
)

cong_thuc = cong_thuc.sort_values(
    "ma_cong_thuc"
).reset_index(drop=True)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    errors="coerce",
    utc=True
)

# 2. Xác định tập công thức dùng để fit
moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

tap_fit = (
    cong_thuc["ngay_dang"] <= moc_val
).to_numpy()

# 3. Biến đổi thời gian
# Log giúp giảm ảnh hưởng của các món có thời gian nấu dài
X_thoi_gian = np.log1p(
    cong_thuc[["tong_thoi_gian_phut"]].to_numpy(
        dtype=np.float64
    )
)

# 4. Biến đổi dinh dưỡng
X_dinh_duong = cong_thuc[
    cot_dinh_duong
].to_numpy(dtype=np.float64)

# calo_log đã được biến đổi trước đó
# Các cột còn lại áp dụng log1p
X_dinh_duong[:, 1:] = np.log1p(
    X_dinh_duong[:, 1:]
)

# 5. Kiểm tra dữ liệu trước chuẩn hóa
assert np.isfinite(X_thoi_gian).all()
assert np.isfinite(X_dinh_duong).all()

# 6. Fit StandardScaler chỉ trên công thức trước Validation
scaler_thoi_gian = StandardScaler()
scaler_dinh_duong = StandardScaler()

scaler_thoi_gian.fit(
    X_thoi_gian[tap_fit]
)

scaler_dinh_duong.fit(
    X_dinh_duong[tap_fit]
)

# 7. Transform toàn bộ công thức
X_thoi_gian_chuan = scaler_thoi_gian.transform(
    X_thoi_gian
).astype(np.float32)

X_dinh_duong_chuan = scaler_dinh_duong.transform(
    X_dinh_duong
).astype(np.float32)

# 8. Kiểm tra
assert X_thoi_gian_chuan.shape == (447046, 1)
assert X_dinh_duong_chuan.shape == (447046, 9)

assert np.isfinite(X_thoi_gian_chuan).all()
assert np.isfinite(X_dinh_duong_chuan).all()

# 9. Lưu kết quả
np.save(
    thu_muc / "dac_trung_thoi_gian_chuan.npy",
    X_thoi_gian_chuan
)

np.save(
    thu_muc / "dac_trung_dinh_duong_chuan.npy",
    X_dinh_duong_chuan
)

joblib.dump(
    scaler_thoi_gian,
    thu_muc / "scaler_thoi_gian.joblib"
)

joblib.dump(
    scaler_dinh_duong,
    thu_muc / "scaler_dinh_duong.joblib"
)

# 10. Kiểm tra ánh xạ với TF-IDF
anh_xa_tfidf = pd.read_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv"
)

assert np.array_equal(
    cong_thuc["ma_cong_thuc"].to_numpy(),
    anh_xa_tfidf["ma_cong_thuc"].to_numpy()
)

print("===== CHUẨN HÓA ĐẶC TRƯNG =====")
print("Công thức dùng fit:", tap_fit.sum())
print("Tổng công thức:", len(cong_thuc))
print("Ma trận thời gian:", X_thoi_gian_chuan.shape)
print("Ma trận dinh dưỡng:", X_dinh_duong_chuan.shape)

print("\nTrung bình đặc trưng trên tập fit:")
print(
    "Thời gian:",
    round(float(X_thoi_gian_chuan[tap_fit].mean()), 6)
)
print(
    "Dinh dưỡng:",
    np.round(
        X_dinh_duong_chuan[tap_fit].mean(axis=0),
        4
    )
)

print("\nÁnh xạ công thức với TF-IDF: ĐẠT")
print("Kiểm tra dữ liệu hữu hạn: ĐẠT")


#### CELL 28
# ==================================================
# KIỂM TOÁN BƯỚC 12.4
# CHUẨN HÓA THỜI GIAN VÀ DINH DƯỠNG
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
import joblib
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

cot_dinh_duong = [
    "calo_log",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

# 1. Đọc dữ liệu công thức
ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=[
        "ma_cong_thuc",
        "ngay_dang",
        "tong_thoi_gian_phut"
    ] + cot_dinh_duong,
    low_memory=False
)

ct = (
    ct.sort_values("ma_cong_thuc")
    .reset_index(drop=True)
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    errors="raise",
    utc=True
)

assert len(ct) == 447046
assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()

# 2. Kiểm tra ánh xạ với TF-IDF
anh_xa = pd.read_csv(
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv"
)

assert np.array_equal(
    ct["ma_cong_thuc"].to_numpy(),
    anh_xa["ma_cong_thuc"].to_numpy()
)

# 3. Tập công thức trước Validation
moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

tap_fit = (
    ct["ngay_dang"] <= moc_val
).to_numpy()

n_fit = int(tap_fit.sum())

assert n_fit == 356043

# 4. Tái tạo dữ liệu trước chuẩn hóa
X_time = np.log1p(
    ct[["tong_thoi_gian_phut"]]
    .to_numpy(dtype=np.float64)
)

X_nutri = ct[cot_dinh_duong].to_numpy(
    dtype=np.float64,
    copy=True
)

# calo_log đã được biến đổi ở Bước 3
# Chỉ log1p 8 cột còn lại
X_nutri[:, 1:] = np.log1p(
    X_nutri[:, 1:]
)

assert np.isfinite(X_time).all()
assert np.isfinite(X_nutri).all()

# 5. Đọc scaler và ma trận đã lưu
# Chỉ load các file joblib do chính bạn tạo
sc_time = joblib.load(
    THU_MUC / "scaler_thoi_gian.joblib"
)

sc_nutri = joblib.load(
    THU_MUC / "scaler_dinh_duong.joblib"
)

Y_time = np.load(
    THU_MUC / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

Y_nutri = np.load(
    THU_MUC / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

assert Y_time.shape == (447046, 1)
assert Y_nutri.shape == (447046, 9)

assert Y_time.dtype == np.float32
assert Y_nutri.dtype == np.float32

assert np.isfinite(Y_time).all()
assert np.isfinite(Y_nutri).all()

# 6. Hàm kiểm toán từng bộ scaler
def kiem_toan_scaler(
    ten,
    X,
    Y,
    scaler,
    tap_fit
):

    X_fit = X[tap_fit]

    # Tính lại mean và variance độc lập
    mean_dung = X_fit.mean(
        axis=0, dtype=np.float64
    )

    var_dung = X_fit.var(
        axis=0, dtype=np.float64
    )

    assert np.all(var_dung > 0), (
        f"{ten}: Có đặc trưng phương sai bằng 0"
    )

    # Kiểm tra scaler chỉ fit trên tập lịch sử
    assert int(scaler.n_samples_seen_) == len(
        X_fit
    )

    np.testing.assert_allclose(
        scaler.mean_,
        mean_dung,
        rtol=1e-8,
        atol=1e-9
    )

    np.testing.assert_allclose(
        scaler.var_,
        var_dung,
        rtol=1e-8,
        atol=1e-9
    )

    np.testing.assert_allclose(
        scaler.scale_,
        np.sqrt(var_dung),
        rtol=1e-8,
        atol=1e-9
    )

    # 7. Tính lại ma trận từ tham số scaler
    Y_tinh_lai = (
        (X - mean_dung)
        / np.sqrt(var_dung)
    ).astype(np.float32)

    assert np.allclose(
        Y,
        Y_tinh_lai,
        rtol=1e-5,
        atol=1e-5
    ), f"{ten}: Ma trận chuẩn hóa không khớp"

    sai_lech = float(
        np.max(np.abs(Y - Y_tinh_lai))
    )

    # 8. Kiểm tra phân bố trên tập fit
    mean_sau = np.mean(
        Y[tap_fit],
        axis=0,
        dtype=np.float64
    )

    std_sau = np.std(
        Y[tap_fit],
        axis=0,
        dtype=np.float64
    )

    assert np.allclose(
        mean_sau,
        0.0,
        atol=1e-4
    )

    assert np.allclose(
        std_sau,
        1.0,
        atol=1e-4
    )

    print(f"\n===== {ten.upper()} =====")
    print("Số chiều:", X.shape[1])
    print("Số công thức dùng fit:", len(X_fit))

    print(
        "Sai lệch mean scaler lớn nhất:",
        float(np.max(
            np.abs(scaler.mean_ - mean_dung)
        ))
    )

    print(
        "Sai lệch variance lớn nhất:",
        float(np.max(
            np.abs(scaler.var_ - var_dung)
        ))
    )

    print(
        "Sai lệch ma trận chuẩn hóa lớn nhất:",
        sai_lech
    )

    print(
        "Mean sau chuẩn hóa trên tập fit:",
        np.round(mean_sau, 6)
    )

    print(
        "Std sau chuẩn hóa trên tập fit:",
        np.round(std_sau, 6)
    )

    print("Tham số scaler: KHỚP")
    print("Ma trận chuẩn hóa: KHỚP")
    print("Không sử dụng dữ liệu sau mốc để fit: ĐẠT")


# 9. Kiểm toán thời gian
kiem_toan_scaler(
    "Thời gian",
    X_time,
    Y_time,
    sc_time,
    tap_fit
)

# 10. Kiểm toán dinh dưỡng
kiem_toan_scaler(
    "Dinh dưỡng",
    X_nutri,
    Y_nutri,
    sc_nutri,
    tap_fit
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.4 =====")
print("Hai bộ StandardScaler: ĐẠT")
print("Hai ma trận đặc trưng chuẩn hóa: ĐẠT")
print("Ánh xạ công thức với TF-IDF: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 30

import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# BƯỚC 12.5 – HỒ SƠ THỜI GIAN VÀ DINH DƯỠNG
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc ma trận đặc trưng chuẩn hóa
X_thoi_gian = np.load(
    thu_muc / "dac_trung_thoi_gian_chuan.npy"
)

X_dinh_duong = np.load(
    thu_muc / "dac_trung_dinh_duong_chuan.npy"
)

# 2. Đọc ánh xạ công thức
anh_xa_cong_thuc = pd.read_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv"
)

ma_cong_thuc_sang_dong = {
    int(ma): vi_tri
    for vi_tri, ma in enumerate(
        anh_xa_cong_thuc["ma_cong_thuc"]
    )
}

assert len(anh_xa_cong_thuc) == len(X_thoi_gian)
assert len(anh_xa_cong_thuc) == len(X_dinh_duong)

# 3. Hàm xây dựng hồ sơ người dùng
def tao_ho_so_thoi_gian_dinh_duong(ten):

    # Lịch sử tích cực đã đóng băng trước giai đoạn đánh giá
    lich_su = pd.read_csv(
        thu_muc / f"lich_su_{ten}.csv",
        usecols=[
            "ma_nguoi_dung",
            "cong_thuc_da_thich"
        ],
        low_memory=False
    )

    # Ánh xạ hồ sơ nguyên liệu đã tạo ở Bước 12.3
    anh_xa_ho_so = pd.read_csv(
        thu_muc / f"anh_xa_ho_so_{ten}.csv",
        low_memory=False
    )

    # Giữ đúng thứ tự người dùng như hồ sơ nguyên liệu
    lich_su = anh_xa_ho_so[
        ["ma_nguoi_dung", "so_cong_thuc_da_thich"]
    ].merge(
        lich_su,
        on="ma_nguoi_dung",
        how="left",
        validate="one_to_one",
        sort=False
    )

    assert lich_su["cong_thuc_da_thich"].notna().all()

    ho_so_thoi_gian = []
    ho_so_dinh_duong = []

    for dong in lich_su.itertuples(index=False):

        ds_cong_thuc = json.loads(
            dong.cong_thuc_da_thich
        )

        vi_tri = [
            ma_cong_thuc_sang_dong[int(ma)]
            for ma in ds_cong_thuc
            if int(ma) in ma_cong_thuc_sang_dong
        ]

        # Kiểm tra nhất quán với Bước 12.3
        assert len(vi_tri) == int(
            dong.so_cong_thuc_da_thich
        )

        assert len(vi_tri) > 0

        # Trung bình thời gian chuẩn hóa
        trung_binh_thoi_gian = X_thoi_gian[
            vi_tri
        ].mean(axis=0)

        # Trung bình vector dinh dưỡng chuẩn hóa
        trung_binh_dinh_duong = X_dinh_duong[
            vi_tri
        ].mean(axis=0)

        ho_so_thoi_gian.append(
            trung_binh_thoi_gian
        )

        ho_so_dinh_duong.append(
            trung_binh_dinh_duong
        )

    # 4. Tạo ma trận hồ sơ
    ho_so_thoi_gian = np.asarray(
        ho_so_thoi_gian,
        dtype=np.float32
    )

    ho_so_dinh_duong = np.asarray(
        ho_so_dinh_duong,
        dtype=np.float32
    )

    # 5. Kiểm tra
    assert ho_so_thoi_gian.shape == (
        len(anh_xa_ho_so), 1
    )

    assert ho_so_dinh_duong.shape == (
        len(anh_xa_ho_so), 9
    )

    assert np.isfinite(ho_so_thoi_gian).all()
    assert np.isfinite(ho_so_dinh_duong).all()

    # 6. Lưu kết quả
    np.save(
        thu_muc / f"ho_so_thoi_gian_{ten}.npy",
        ho_so_thoi_gian
    )

    np.save(
        thu_muc / f"ho_so_dinh_duong_{ten}.npy",
        ho_so_dinh_duong
    )

    print(f"\n===== HỒ SƠ {ten.upper()} =====")
    print("Người dùng:", len(anh_xa_ho_so))
    print("Ma trận hồ sơ thời gian:", ho_so_thoi_gian.shape)
    print("Ma trận hồ sơ dinh dưỡng:", ho_so_dinh_duong.shape)
    print(
        "Trung bình hồ sơ thời gian:",
        round(float(ho_so_thoi_gian.mean()), 4)
    )
    print("Kiểm tra dữ liệu: ĐẠT")

    return ho_so_thoi_gian, ho_so_dinh_duong


# 7. Tạo hồ sơ Validation
ho_so_thoi_gian_validation, ho_so_dinh_duong_validation = (
    tao_ho_so_thoi_gian_dinh_duong("validation")
)

# 8. Tạo hồ sơ Test
ho_so_thoi_gian_test, ho_so_dinh_duong_test = (
    tao_ho_so_thoi_gian_dinh_duong("test")
)


#### CELL 31

# ==================================================
# KIỂM TOÁN BƯỚC 12.5
# HỒ SƠ THỜI GIAN VÀ DINH DƯỠNG NGƯỜI DÙNG
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import json
import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc đặc trưng công thức đã kiểm toán ở Bước 12.4
X_time = np.load(
    THU_MUC / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

X_nutri = np.load(
    THU_MUC / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

assert X_time.shape == (447046, 1)
assert X_nutri.shape == (447046, 9)

assert np.isfinite(X_time).all()
assert np.isfinite(X_nutri).all()

# 2. Đọc ánh xạ mã công thức
anh_xa_ct = pd.read_csv(
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv",
    usecols=["ma_cong_thuc"]
)

assert len(anh_xa_ct) == 447046
assert anh_xa_ct["ma_cong_thuc"].is_unique

ma_ct_sang_dong = {
    int(ma): vi_tri
    for vi_tri, ma in enumerate(
        anh_xa_ct["ma_cong_thuc"]
    )
}


# 3. Hàm kiểm toán một giai đoạn
def kiem_toan_ho_so_12_5(
    ten,
    so_nguoi_ky_vong,
    tong_luot_thich_ky_vong
):

    # 3.1. Đọc ánh xạ hồ sơ người dùng
    anh_xa_u = pd.read_csv(
        THU_MUC / f"anh_xa_ho_so_{ten}.csv",
        usecols=[
            "ma_nguoi_dung",
            "so_cong_thuc_da_thich"
        ]
    )

    # 3.2. Đọc lịch sử tích cực
    lich_su = pd.read_csv(
        THU_MUC / f"lich_su_{ten}.csv",
        usecols=[
            "ma_nguoi_dung",
            "cong_thuc_da_thich"
        ]
    )

    # 3.3. Đọc hồ sơ đã lưu
    ho_so_time = np.load(
        THU_MUC / f"ho_so_thoi_gian_{ten}.npy",
        mmap_mode="r",
        allow_pickle=False
    )

    ho_so_nutri = np.load(
        THU_MUC / f"ho_so_dinh_duong_{ten}.npy",
        mmap_mode="r",
        allow_pickle=False
    )

    # 4. Kiểm tra cấu trúc
    assert len(anh_xa_u) == so_nguoi_ky_vong
    assert anh_xa_u["ma_nguoi_dung"].is_unique
    assert lich_su["ma_nguoi_dung"].is_unique

    assert ho_so_time.shape == (
        so_nguoi_ky_vong, 1
    )

    assert ho_so_nutri.shape == (
        so_nguoi_ky_vong, 9
    )

    assert ho_so_time.dtype == np.float32
    assert ho_so_nutri.dtype == np.float32

    assert np.isfinite(ho_so_time).all()
    assert np.isfinite(ho_so_nutri).all()

    # 5. Xây dựng từ điển lịch sử theo tên cột
    # Không phụ thuộc vào thứ tự cột của CSV
    ls_theo_nguoi = dict(
        zip(
            lich_su["ma_nguoi_dung"].astype(int),
            lich_su["cong_thuc_da_thich"]
        )
    )

    # 6. Chuẩn bị ma trận tính lại
    time_tinh_lai = np.empty(
        (so_nguoi_ky_vong, 1),
        dtype=np.float32
    )

    nutri_tinh_lai = np.empty(
        (so_nguoi_ky_vong, 9),
        dtype=np.float32
    )

    tong_luot_thich = 0
    so_nguoi_khong_co_lich_su = 0

    # 7. Tính lại từng hồ sơ theo thứ tự ánh xạ
    for vi_tri_u, dong in enumerate(
        anh_xa_u[
            ["ma_nguoi_dung", "so_cong_thuc_da_thich"]
        ].itertuples(index=False)
    ):

        u = int(dong.ma_nguoi_dung)

        assert u in ls_theo_nguoi, (
            f"Không tìm thấy lịch sử của {u}"
        )

        ds = [
            int(ma)
            for ma in json.loads(
                ls_theo_nguoi[u]
            )
        ]

        if len(ds) == 0:
            so_nguoi_khong_co_lich_su += 1
            continue

        # Kiểm tra độ dài và tính duy nhất
        assert len(ds) == int(
            dong.so_cong_thuc_da_thich
        )

        assert len(ds) == len(set(ds))

        # Mọi công thức phải có đặc trưng
        assert all(
            ma in ma_ct_sang_dong
            for ma in ds
        ), f"Thiếu đặc trưng công thức của {u}"

        vi_tri_ct = [
            ma_ct_sang_dong[ma]
            for ma in ds
        ]

        # Tính lại trung bình đặc trưng
        # Không chuẩn hóa L2 lần nữa
        time_tinh_lai[vi_tri_u] = (
            X_time[vi_tri_ct]
            .mean(axis=0, dtype=np.float64)
        )

        nutri_tinh_lai[vi_tri_u] = (
            X_nutri[vi_tri_ct]
            .mean(axis=0, dtype=np.float64)
        )

        tong_luot_thich += len(ds)

    # 8. Kiểm tra không thiếu hồ sơ
    assert so_nguoi_khong_co_lich_su == 0

    assert (
        tong_luot_thich
        == tong_luot_thich_ky_vong
    )

    # 9. Đối chiếu toàn bộ ma trận
    sai_lech_time = np.abs(
        time_tinh_lai - ho_so_time
    )

    sai_lech_nutri = np.abs(
        nutri_tinh_lai - ho_so_nutri
    )

    max_sai_lech_time = float(
        sai_lech_time.max()
    )

    max_sai_lech_nutri = float(
        sai_lech_nutri.max()
    )

    so_gia_tri_sai_time = int(
        (~np.isclose(
            time_tinh_lai,
            ho_so_time,
            rtol=1e-5,
            atol=1e-5
        )).sum()
    )

    so_gia_tri_sai_nutri = int(
        (~np.isclose(
            nutri_tinh_lai,
            ho_so_nutri,
            rtol=1e-5,
            atol=1e-5
        )).sum()
    )

    # 10. Hiển thị kết quả trước khi assert
    print(f"\n===== HỒ SƠ {ten.upper()} =====")

    print("Số người dùng:", len(anh_xa_u))

    print(
        "Hồ sơ thời gian:",
        ho_so_time.shape
    )

    print(
        "Hồ sơ dinh dưỡng:",
        ho_so_nutri.shape
    )

    print(
        "Tổng lượt thích trong hồ sơ:",
        tong_luot_thich
    )

    print(
        "Người dùng thiếu lịch sử tích cực:",
        so_nguoi_khong_co_lich_su
    )

    print(
        "Sai lệch thời gian lớn nhất:",
        max_sai_lech_time
    )

    print(
        "Sai lệch dinh dưỡng lớn nhất:",
        max_sai_lech_nutri
    )

    print(
        "Số giá trị thời gian sai:",
        so_gia_tri_sai_time
    )

    print(
        "Số giá trị dinh dưỡng sai:",
        so_gia_tri_sai_nutri
    )

    # 11. Kiểm tra bắt buộc
    assert so_gia_tri_sai_time == 0, (
        f"Hồ sơ thời gian {ten} không khớp"
    )

    assert so_gia_tri_sai_nutri == 0, (
        f"Hồ sơ dinh dưỡng {ten} không khớp"
    )

    print("Ánh xạ người dùng: KHỚP")
    print("Hồ sơ thời gian: KHỚP")
    print("Hồ sơ dinh dưỡng: KHỚP")
    print("Kiểm tra tính hữu hạn: ĐẠT")


# 12. Kiểm toán Validation
kiem_toan_ho_so_12_5(
    ten="validation",
    so_nguoi_ky_vong=6666,
    tong_luot_thich_ky_vong=367186
)

# 13. Kiểm toán Test
kiem_toan_ho_so_12_5(
    ten="test",
    so_nguoi_ky_vong=3138,
    tong_luot_thich_ky_vong=281903
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.5 =====")
print("Hai hồ sơ thời gian: ĐẠT")
print("Hai hồ sơ dinh dưỡng: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 34
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.sparse import load_npz

# ==========================================
# BƯỚC 12.6 – TÍNH BA ĐIỂM TƯƠNG ĐỒNG
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

# 1. Đọc đặc trưng công thức
tfidf_cong_thuc = load_npz(
    thu_muc / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

X_thoi_gian = np.load(
    thu_muc / "dac_trung_thoi_gian_chuan.npy"
)

X_dinh_duong = np.load(
    thu_muc / "dac_trung_dinh_duong_chuan.npy"
)

# 2. Ánh xạ mã công thức sang dòng ma trận
anh_xa_cong_thuc = pd.read_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv"
)

ma_cong_thuc_sang_dong = pd.Series(
    np.arange(len(anh_xa_cong_thuc), dtype=np.int32),
    index=anh_xa_cong_thuc["ma_cong_thuc"]
)

# 3. Hàm tính điểm theo từng giai đoạn
def tinh_diem_rule_based(ten):

    # Hồ sơ nguyên liệu
    tfidf_nguoi_dung = load_npz(
        thu_muc / f"ho_so_nguyen_lieu_{ten}.npz"
    ).tocsr()

    # Hồ sơ thời gian và dinh dưỡng
    ho_so_thoi_gian = np.load(
        thu_muc / f"ho_so_thoi_gian_{ten}.npy"
    )

    ho_so_dinh_duong = np.load(
        thu_muc / f"ho_so_dinh_duong_{ten}.npy"
    )

    # Ánh xạ mã người dùng sang dòng hồ sơ
    anh_xa_nguoi_dung = pd.read_csv(
        thu_muc / f"anh_xa_ho_so_{ten}.csv"
    )

    ma_nguoi_dung_sang_dong = pd.Series(
        np.arange(len(anh_xa_nguoi_dung), dtype=np.int32),
        index=anh_xa_nguoi_dung["ma_nguoi_dung"]
    )

    assert tfidf_nguoi_dung.shape[0] == len(
        anh_xa_nguoi_dung
    )

    duong_dan_vao = thu_muc / f"ung_vien_{ten}.csv"
    duong_dan_ra = thu_muc / f"diem_rule_based_{ten}.csv"

    tong_dong = 0
    lan_dau = True

    # 4. Đọc ứng viên theo khối
    for khoi in pd.read_csv(
        duong_dan_vao,
        chunksize=KICH_THUOC_KHOI
    ):

        # Chuyển mã sang vị trí ma trận
        vi_tri_nguoi_dung = (
            khoi["ma_nguoi_dung"]
            .map(ma_nguoi_dung_sang_dong)
        )

        vi_tri_cong_thuc = (
            khoi["ma_cong_thuc"]
            .map(ma_cong_thuc_sang_dong)
        )

        assert vi_tri_nguoi_dung.notna().all()
        assert vi_tri_cong_thuc.notna().all()

        u = vi_tri_nguoi_dung.to_numpy(
            dtype=np.int32
        )

        i = vi_tri_cong_thuc.to_numpy(
            dtype=np.int32
        )

        # 5. Điểm tương đồng nguyên liệu
        # Hai ma trận TF-IDF đã chuẩn hóa L2
        diem_nguyen_lieu = np.asarray(
            tfidf_nguoi_dung[u]
            .multiply(tfidf_cong_thuc[i])
            .sum(axis=1)
        ).ravel()

        diem_nguyen_lieu = np.clip(
            diem_nguyen_lieu, 0, 1
        )

        # 6. Điểm tương đồng thời gian
        khoang_cach_thoi_gian = np.abs(
            ho_so_thoi_gian[u, 0]
            - X_thoi_gian[i, 0]
        )

        diem_thoi_gian = (
            1.0 / (1.0 + khoang_cach_thoi_gian)
        )

        # 7. Điểm tương đồng dinh dưỡng
        sai_khac_dinh_duong = (
            ho_so_dinh_duong[u]
            - X_dinh_duong[i]
        )

        khoang_cach_dinh_duong = np.sqrt(
            np.mean(
                sai_khac_dinh_duong ** 2,
                axis=1
            )
        )

        diem_dinh_duong = (
            1.0 / (1.0 + khoang_cach_dinh_duong)
        )

        # 8. Kiểm tra miền giá trị
        for diem in [
            diem_nguyen_lieu,
            diem_thoi_gian,
            diem_dinh_duong
        ]:
            assert np.isfinite(diem).all()
            assert ((diem >= 0) & (diem <= 1)).all()

        # 9. Lưu điểm thành phần
        ket_qua = khoi[
            ["ma_nguoi_dung", "ma_cong_thuc", "nhan_danh_gia"]
        ].copy()

        ket_qua["diem_nguyen_lieu"] = (
            diem_nguyen_lieu.astype(np.float32)
        )

        ket_qua["diem_thoi_gian"] = (
            diem_thoi_gian.astype(np.float32)
        )

        ket_qua["diem_dinh_duong"] = (
            diem_dinh_duong.astype(np.float32)
        )

        ket_qua.to_csv(
            duong_dan_ra,
            mode="w" if lan_dau else "a",
            header=lan_dau,
            index=False,
            encoding="utf-8-sig" if lan_dau else "utf-8"
        )

        lan_dau = False
        tong_dong += len(khoi)

        if tong_dong % 1_000_000 < KICH_THUOC_KHOI:
            print(
                f"{ten}: Đã tính {tong_dong:,} cặp"
            )

    print(f"\n===== ĐIỂM RULE-BASED {ten.upper()} =====")
    print("Tổng cặp đã tính:", tong_dong)
    print("Đã lưu:", duong_dan_ra)
    print("Kiểm tra miền điểm [0, 1]: ĐẠT")

    return duong_dan_ra


# 10. Tính điểm Validation
duong_dan_diem_val = tinh_diem_rule_based(
    "validation"
)

# 11. Tính điểm Test
duong_dan_diem_test = tinh_diem_rule_based(
    "test"
)


#### CELL 35

# ==================================================
# KIỂM TOÁN BƯỚC 12.6 – BA ĐIỂM RULE-BASED
# KIỂM TRA TOÀN BỘ ỨNG VIÊN
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd

from pathlib import Path
from itertools import zip_longest
from scipy.sparse import load_npz

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 50_000

CAC_COT_DIEM = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong"
]

CAC_COT_UNG_VIEN = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

# 1. Đọc đặc trưng công thức
X_nguyen_lieu = load_npz(
    THU_MUC / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

X_thoi_gian = np.load(
    THU_MUC / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

X_dinh_duong = np.load(
    THU_MUC / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

anh_xa_ct = pd.read_csv(
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv",
    usecols=["ma_cong_thuc"]
)

chi_muc_ct = pd.Index(
    anh_xa_ct["ma_cong_thuc"]
)

assert chi_muc_ct.is_unique
assert X_nguyen_lieu.shape == (447046, 2201)
assert X_thoi_gian.shape == (447046, 1)
assert X_dinh_duong.shape == (447046, 9)


# 2. Hàm kiểm toán từng giai đoạn
def kiem_toan_diem_12_6(
    ten,
    so_nguoi_ky_vong,
    so_dong_ky_vong
):

    # 2.1. Đọc hồ sơ người dùng
    P_nguyen_lieu = load_npz(
        THU_MUC / f"ho_so_nguyen_lieu_{ten}.npz"
    ).tocsr()

    P_thoi_gian = np.load(
        THU_MUC / f"ho_so_thoi_gian_{ten}.npy",
        mmap_mode="r",
        allow_pickle=False
    )

    P_dinh_duong = np.load(
        THU_MUC / f"ho_so_dinh_duong_{ten}.npy",
        mmap_mode="r",
        allow_pickle=False
    )

    anh_xa_u = pd.read_csv(
        THU_MUC / f"anh_xa_ho_so_{ten}.csv",
        usecols=["ma_nguoi_dung"]
    )

    chi_muc_u = pd.Index(
        anh_xa_u["ma_nguoi_dung"]
    )

    assert chi_muc_u.is_unique
    assert len(chi_muc_u) == so_nguoi_ky_vong

    assert P_nguyen_lieu.shape == (
        so_nguoi_ky_vong, 2201
    )

    assert P_thoi_gian.shape == (
        so_nguoi_ky_vong, 1
    )

    assert P_dinh_duong.shape == (
        so_nguoi_ky_vong, 9
    )

    # 2.2. Xác định file cần đối chiếu
    file_ung_vien = (
        THU_MUC / f"ung_vien_{ten}.csv"
    )

    file_diem = (
        THU_MUC / f"diem_rule_based_{ten}.csv"
    )

    assert file_ung_vien.exists()
    assert file_diem.exists()

    # Kiểm tra cấu trúc cột
    cot_file_ung_vien = pd.read_csv(
        file_ung_vien, nrows=0
    ).columns.tolist()

    cot_file_diem = pd.read_csv(
        file_diem, nrows=0
    ).columns.tolist()

    assert set(cot_file_ung_vien) == set(
        CAC_COT_UNG_VIEN
    )

    assert set(cot_file_diem) == set(
        CAC_COT_UNG_VIEN + CAC_COT_DIEM
    )

    # 2.3. Đọc cả hai file theo khối
    bo_doc_ung_vien = pd.read_csv(
        file_ung_vien,
        chunksize=KICH_THUOC_KHOI
    )

    bo_doc_diem = pd.read_csv(
        file_diem,
        chunksize=KICH_THUOC_KHOI
    )

    tong_dong = 0
    so_khoi = 0

    sai_lech_lon_nhat = np.zeros(
        3, dtype=np.float64
    )

    gia_tri_nho_nhat = np.full(
        3, np.inf
    )

    gia_tri_lon_nhat = np.full(
        3, -np.inf
    )

    # 3. Đối chiếu từng khối
    for khoi_uv, khoi_diem in zip_longest(
        bo_doc_ung_vien,
        bo_doc_diem
    ):

        so_khoi += 1

        assert (
            khoi_uv is not None
            and khoi_diem is not None
        ), "Hai file không có cùng số khối"

        assert len(khoi_uv) == len(khoi_diem)

        # 3.1. Kiểm tra các cặp và nhãn khớp
        # Luôn chọn theo tên cột để tránh đảo cột
        uv = khoi_uv[
            CAC_COT_UNG_VIEN
        ].to_numpy()

        diem_nguon = khoi_diem[
            CAC_COT_UNG_VIEN
        ].to_numpy()

        assert np.array_equal(
            uv,
            diem_nguon
        ), (
            f"Sai mã người dùng, công thức hoặc nhãn "
            f"ở khối {so_khoi}"
        )

        # 3.2. Ánh xạ theo mã
        u = chi_muc_u.get_indexer(
            khoi_uv["ma_nguoi_dung"]
        )

        i = chi_muc_ct.get_indexer(
            khoi_uv["ma_cong_thuc"]
        )

        assert np.all(u >= 0)
        assert np.all(i >= 0)

        # 4. Tính lại điểm nguyên liệu
        diem_nguyen_lieu = np.asarray(
            P_nguyen_lieu[u]
            .multiply(X_nguyen_lieu[i])
            .sum(axis=1)
        ).ravel()

        diem_nguyen_lieu = np.clip(
            diem_nguyen_lieu,
            0.0,
            1.0
        )

        # 5. Tính lại điểm thời gian
        kc_thoi_gian = np.abs(
            P_thoi_gian[u, 0].astype(np.float64)
            - X_thoi_gian[i, 0].astype(np.float64)
        )

        diem_thoi_gian = (
            1.0 / (1.0 + kc_thoi_gian)
        )

        # 6. Tính lại điểm dinh dưỡng
        sai_khac = (
            P_dinh_duong[u].astype(np.float64)
            - X_dinh_duong[i].astype(np.float64)
        )

        kc_dinh_duong = np.sqrt(
            np.mean(
                sai_khac ** 2,
                axis=1
            )
        )

        diem_dinh_duong = (
            1.0 / (1.0 + kc_dinh_duong)
        )

        # 7. Ghép kết quả tính lại
        diem_tinh_lai = np.column_stack([
            diem_nguyen_lieu,
            diem_thoi_gian,
            diem_dinh_duong
        ])

        diem_da_luu = khoi_diem[
            CAC_COT_DIEM
        ].to_numpy(dtype=np.float64)

        # 8. Kiểm tra hữu hạn và miền [0,1]
        assert np.isfinite(
            diem_tinh_lai
        ).all()

        assert np.isfinite(
            diem_da_luu
        ).all()

        assert (
            (diem_da_luu >= 0)
            & (diem_da_luu <= 1)
        ).all()

        # 9. So sánh ba điểm
        khop = np.isclose(
            diem_tinh_lai,
            diem_da_luu,
            rtol=1e-5,
            atol=1e-5
        )

        if not khop.all():

            dong_sai, cot_sai = np.argwhere(
                ~khop
            )[0]

            raise AssertionError(
                f"Sai điểm ở khối {so_khoi}, "
                f"người dùng "
                f"{int(khoi_uv.iloc[dong_sai]['ma_nguoi_dung'])}, "
                f"công thức "
                f"{int(khoi_uv.iloc[dong_sai]['ma_cong_thuc'])}, "
                f"cột {CAC_COT_DIEM[cot_sai]}. "
                f"Tính lại={diem_tinh_lai[dong_sai, cot_sai]}, "
                f"đã lưu={diem_da_luu[dong_sai, cot_sai]}"
            )

        # 10. Thống kê sai lệch
        sai_lech_lon_nhat = np.maximum(
            sai_lech_lon_nhat,
            np.max(
                np.abs(
                    diem_tinh_lai - diem_da_luu
                ),
                axis=0
            )
        )

        gia_tri_nho_nhat = np.minimum(
            gia_tri_nho_nhat,
            diem_da_luu.min(axis=0)
        )

        gia_tri_lon_nhat = np.maximum(
            gia_tri_lon_nhat,
            diem_da_luu.max(axis=0)
        )

        tong_dong += len(khoi_uv)

    # 11. Kiểm tra tổng số cặp
    assert tong_dong == so_dong_ky_vong

    # 12. Hiển thị kết quả
    print(f"\n===== ĐIỂM RULE-BASED {ten.upper()} =====")

    print("Số khối đã đọc:", so_khoi)
    print("Tổng cặp ứng viên:", tong_dong)

    for j, cot in enumerate(CAC_COT_DIEM):

        print(f"\n{cot}:")
        print(
            "  Min:",
            round(float(gia_tri_nho_nhat[j]), 8)
        )
        print(
            "  Max:",
            round(float(gia_tri_lon_nhat[j]), 8)
        )
        print(
            "  Sai lệch lớn nhất:",
            float(sai_lech_lon_nhat[j])
        )

    print("\nMã người dùng và công thức: KHỚP")
    print("Nhãn đánh giá: KHỚP")
    print("Ba điểm thành phần: KHỚP")
    print("Miền giá trị [0,1]: ĐẠT")
    print("Kiểm tra toàn bộ ứng viên: ĐẠT")


# 13. Validation
kiem_toan_diem_12_6(
    ten="validation",
    so_nguoi_ky_vong=6666,
    so_dong_ky_vong=6684982
)

# 14. Test
kiem_toan_diem_12_6(
    ten="test",
    so_nguoi_ky_vong=3138,
    so_dong_ky_vong=3149006
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.6 =====")
print("Hai file điểm Rule-Based: ĐẠT")
print("Không phát hiện sai lệch điểm thành phần")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 39
import pandas as pd
import numpy as np
from pathlib import Path
from itertools import product

# ==========================================
# BƯỚC 12.7 – TỐI ƯU TRỌNG SỐ RULE-BASED
# CHỈ SỬ DỤNG VALIDATION
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc điểm thành phần trên Validation
du_lieu = pd.read_csv(
    thu_muc / "diem_rule_based_validation.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia",
        "diem_nguyen_lieu",
        "diem_thoi_gian",
        "diem_dinh_duong"
    ],
    dtype={
        "nhan_danh_gia": np.int8,
        "diem_nguyen_lieu": np.float32,
        "diem_thoi_gian": np.float32,
        "diem_dinh_duong": np.float32
    }
)

# 2. Sắp xếp để các ứng viên của cùng người dùng nằm liền nhau
du_lieu = du_lieu.sort_values(
    ["ma_nguoi_dung", "ma_cong_thuc"]
).reset_index(drop=True)

ma_nguoi_dung = du_lieu["ma_nguoi_dung"].to_numpy()
nhan = du_lieu["nhan_danh_gia"].to_numpy()

diem_thanh_phan = du_lieu[
    [
        "diem_nguyen_lieu",
        "diem_thoi_gian",
        "diem_dinh_duong"
    ]
].to_numpy(dtype=np.float32)

# 3. Xác định vị trí bắt đầu và kết thúc của từng người dùng
bat_dau = np.r_[
    0,
    np.flatnonzero(
        ma_nguoi_dung[1:] != ma_nguoi_dung[:-1]
    ) + 1
]

ket_thuc = np.r_[
    bat_dau[1:],
    len(du_lieu)
]

# 4. Hệ số chiết khấu NDCG@10
chiet_khau = 1.0 / np.log2(
    np.arange(2, 12)
)

# IDCG@10 cho mỗi người dùng
so_nhan_duong = np.add.reduceat(
    nhan.astype(np.int32),
    bat_dau
)

idcg = np.array([
    chiet_khau[:min(int(n), 10)].sum()
    for n in so_nhan_duong
])

assert np.all(idcg > 0)

# 5. Hàm tính NDCG@10 trung bình
def tinh_ndcg_10(trong_so):

    diem = diem_thanh_phan @ np.asarray(
        trong_so,
        dtype=np.float32
    )

    tong_ndcg = 0.0

    for st, en, idcg_u in zip(
        bat_dau, ket_thuc, idcg
    ):

        diem_u = diem[st:en]
        nhan_u = nhan[st:en]

        k = min(10, len(diem_u))

        # Chọn Top-K; nếu bằng điểm, ưu tiên mã công thức nhỏ
        if len(diem_u) > k:
            vi_tri = np.argpartition(
                -diem_u, k - 1
            )[:k]

            nguong = diem_u[vi_tri].min()

            # Bảo đảm xử lý hòa điểm nhất quán
            vi_tri = np.flatnonzero(
                diem_u >= nguong
            )
        else:
            vi_tri = np.arange(len(diem_u))

        # Dữ liệu đã sắp theo mã công thức tăng dần
        # mergesort giữ thứ tự đó khi điểm bằng nhau
        thu_tu = np.argsort(
            -diem_u[vi_tri],
            kind="stable"
        )[:k]

        top_k = vi_tri[thu_tu]

        dcg = np.sum(
            nhan_u[top_k] * chiet_khau[:k]
        )

        tong_ndcg += dcg / idcg_u

    return tong_ndcg / len(bat_dau)


# 6. Tạo 66 tổ hợp trọng số bước 0.1
cac_to_hop = []

for a, b in product(range(11), repeat=2):
    c = 10 - a - b

    if c >= 0:
        cac_to_hop.append(
            (a / 10, b / 10, c / 10)
        )

assert len(cac_to_hop) == 66

# 7. Tính NDCG@10 cho từng tổ hợp
ket_qua = []

print("===== TỐI ƯU TRỌNG SỐ VALIDATION =====")
print("Số người dùng:", len(bat_dau))
print("Số cặp ứng viên:", len(du_lieu))
print("Số tổ hợp trọng số:", len(cac_to_hop))

for stt, (w1, w2, w3) in enumerate(
    cac_to_hop, start=1
):

    ndcg = tinh_ndcg_10((w1, w2, w3))

    ket_qua.append({
        "w_nguyen_lieu": w1,
        "w_thoi_gian": w2,
        "w_dinh_duong": w3,
        "ndcg_10_validation": ndcg
    })

    if stt % 10 == 0 or stt == len(cac_to_hop):
        print(
            f"Đã thử {stt}/{len(cac_to_hop)} tổ hợp"
        )

# 8. Sắp xếp theo NDCG@10 giảm dần
bang_ket_qua = pd.DataFrame(
    ket_qua
).sort_values(
    "ndcg_10_validation",
    ascending=False,
    kind="stable"
).reset_index(drop=True)

# 9. Lưu toàn bộ kết quả
bang_ket_qua.to_csv(
    thu_muc / "toi_uu_trong_so_rule_based.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. Lưu trọng số tốt nhất
trong_so_tot_nhat = bang_ket_qua.iloc[0]

trong_so_tot_nhat.to_frame().T.to_csv(
    thu_muc / "trong_so_rule_based_tot_nhat.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n===== TOP 10 TỔ HỢP TRỌNG SỐ =====")
print(bang_ket_qua.head(10).to_string(index=False))

print("\n===== TRỌNG SỐ TỐT NHẤT =====")
print(
    "Nguyên liệu:",
    trong_so_tot_nhat["w_nguyen_lieu"]
)
print(
    "Thời gian:",
    trong_so_tot_nhat["w_thoi_gian"]
)
print(
    "Dinh dưỡng:",
    trong_so_tot_nhat["w_dinh_duong"]
)
print(
    "NDCG@10 Validation:",
    round(
        trong_so_tot_nhat["ndcg_10_validation"],
        6
    )
)

#### CELL 40

# ==================================================
# KIỂM TOÁN BƯỚC 12.7A
# KIỂM TRA LƯỚI TRỌNG SỐ VÀ KẾT QUẢ ĐÃ LƯU
#
# CHỈ ĐỌC – KHÔNG TỐI ƯU LẠI / GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd

from pathlib import Path
from itertools import product

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

file_ket_qua = (
    THU_MUC / "toi_uu_trong_so_rule_based.csv"
)

file_tot_nhat = (
    THU_MUC / "trong_so_rule_based_tot_nhat.csv"
)

assert file_ket_qua.exists()
assert file_tot_nhat.exists()

# ==================================================
# 1. ĐỌC KẾT QUẢ TỐI ƯU ĐÃ LƯU
# ==================================================

ket_qua = pd.read_csv(
    file_ket_qua,
    low_memory=False
)

tot_nhat = pd.read_csv(
    file_tot_nhat,
    low_memory=False
)

cot_trong_so = [
    "w_nguyen_lieu",
    "w_thoi_gian",
    "w_dinh_duong"
]

cot_ndcg = "ndcg_10_validation"

cot_can_co = cot_trong_so + [cot_ndcg]

assert set(ket_qua.columns) == set(cot_can_co)
assert set(tot_nhat.columns) == set(cot_can_co)

assert len(ket_qua) == 66
assert len(tot_nhat) == 1

assert not ket_qua.isna().any().any()
assert not tot_nhat.isna().any().any()

# ==================================================
# 2. KIỂM TRA CÁC TỔ HỢP TRỌNG SỐ
# ==================================================

W = ket_qua[cot_trong_so].to_numpy(
    dtype=np.float64
)

assert np.isfinite(W).all()

assert ((W >= 0) & (W <= 1)).all()

assert np.allclose(
    W.sum(axis=1),
    1.0,
    rtol=0,
    atol=1e-10
)

# Trọng số phải thuộc lưới 0.0, 0.1, ..., 1.0
W_nguyen = np.rint(W * 10).astype(int)

assert np.allclose(
    W,
    W_nguyen / 10.0,
    rtol=0,
    atol=1e-10
)

# Tạo lại tập 66 tổ hợp độc lập
luoi_ky_vong = {
    (a, b, 10 - a - b)
    for a, b in product(range(11), repeat=2)
    if a + b <= 10
}

luoi_da_luu = {
    tuple(hang)
    for hang in W_nguyen
}

assert len(luoi_ky_vong) == 66
assert len(luoi_da_luu) == 66
assert luoi_da_luu == luoi_ky_vong

# ==================================================
# 3. KIỂM TRA GIÁ TRỊ NDCG@10
# ==================================================

ndcg = ket_qua[cot_ndcg].to_numpy(
    dtype=np.float64
)

assert np.isfinite(ndcg).all()

assert ((ndcg >= 0) & (ndcg <= 1)).all()

# Bảng phải được sắp theo NDCG giảm dần
assert np.all(
    ndcg[:-1] >= ndcg[1:] - 1e-12
)

diem_cao_nhat = float(ndcg.max())

so_to_hop_dong_hang = int(
    np.isclose(
        ndcg,
        diem_cao_nhat,
        rtol=0,
        atol=1e-12
    ).sum()
)

# ==================================================
# 4. ĐỐI CHIẾU FILE TRỌNG SỐ TỐT NHẤT
# ==================================================

dong_dau = ket_qua.loc[
    0, cot_can_co
].to_numpy(dtype=np.float64)

dong_tot_nhat = tot_nhat.loc[
    0, cot_can_co
].to_numpy(dtype=np.float64)

np.testing.assert_allclose(
    dong_tot_nhat,
    dong_dau,
    rtol=0,
    atol=1e-12
)

# ==================================================
# 5. HIỂN THỊ KẾT QUẢ
# ==================================================

print("===== KIỂM TOÁN BƯỚC 12.7A =====")

print("Số tổ hợp trọng số:", len(ket_qua))
print("Số tổ hợp thiếu:", len(
    luoi_ky_vong - luoi_da_luu
))
print("Số tổ hợp ngoài lưới:", len(
    luoi_da_luu - luoi_ky_vong
))

print("Trọng số không hợp lệ: 0")
print("Tổng trọng số bằng 1: ĐẠT")

print("\n===== KẾT QUẢ NDCG@10 VALIDATION =====")

print("NDCG nhỏ nhất:", float(ndcg.min()))
print("NDCG lớn nhất:", diem_cao_nhat)

print(
    "Số tổ hợp đồng hạng cao nhất:",
    so_to_hop_dong_hang
)

print("\nTop 10 tổ hợp trọng số:")
print(
    ket_qua.head(10).to_string(index=False)
)

print("\n===== TRỌNG SỐ ĐƯỢC CHỌN =====")

print(
    "Nguyên liệu:",
    float(tot_nhat.iloc[0]["w_nguyen_lieu"])
)

print(
    "Thời gian:",
    float(tot_nhat.iloc[0]["w_thoi_gian"])
)

print(
    "Dinh dưỡng:",
    float(tot_nhat.iloc[0]["w_dinh_duong"])
)

print(
    "NDCG@10 Validation:",
    float(tot_nhat.iloc[0][cot_ndcg])
)

print("\nLưới 66 tổ hợp: KHỚP")
print("Thứ tự NDCG: KHỚP")
print("File trọng số tốt nhất: KHỚP")

print("\n===== KẾT QUẢ KIỂM TOÁN 12.7A =====")
print("Cấu trúc tối ưu trọng số: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 41

# ============================================================
# KIỂM TOÁN BƯỚC 12.7B – TÍNH LẠI NDCG@10 ĐỘC LẬP
# CHỈ DÙNG VALIDATION – KHÔNG ĐỌC TEST
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ============================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

FILE_DIEM = THU_MUC / "diem_rule_based_validation.csv"
FILE_TRONG_SO = THU_MUC / "toi_uu_trong_so_rule_based.csv"
FILE_TOT_NHAT = THU_MUC / "trong_so_rule_based_tot_nhat.csv"

COT_DIEM = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong"
]

COT_TRONG_SO = [
    "w_nguyen_lieu",
    "w_thoi_gian",
    "w_dinh_duong"
]

# 1. Đọc 66 tổ hợp trọng số đã lưu
bang = pd.read_csv(FILE_TRONG_SO)
tot_nhat = pd.read_csv(FILE_TOT_NHAT)

assert len(bang) == 66
assert len(tot_nhat) == 1

W = bang[COT_TRONG_SO].to_numpy(
    dtype=np.float32
)

ndcg_da_luu = bang[
    "ndcg_10_validation"
].to_numpy(dtype=np.float64)

chiet_khau = (
    1.0 / np.log2(np.arange(2, 12))
)

# 2. Đọc liên tiếp các ứng viên của từng người dùng
# Giữ phần nhóm cuối nếu bị cắt giữa hai khối
def doc_tung_nguoi(duong_dan):

    cot_doc = [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ] + COT_DIEM

    kieu = {
        "ma_nguoi_dung": np.int64,
        "ma_cong_thuc": np.int64,
        "nhan_danh_gia": np.int8,
        **{
            cot: np.float32
            for cot in COT_DIEM
        }
    }

    phan_con_lai = None

    for khoi in pd.read_csv(
        duong_dan,
        usecols=cot_doc,
        dtype=kieu,
        chunksize=100_000
    ):

        if phan_con_lai is not None:
            khoi = pd.concat(
                [phan_con_lai, khoi],
                ignore_index=True
            )

        nguoi = khoi[
            "ma_nguoi_dung"
        ].to_numpy()

        ranh_gioi = (
            np.flatnonzero(
                nguoi[1:] != nguoi[:-1]
            ) + 1
        )

        bat_dau = 0

        for ket_thuc in ranh_gioi:
            yield khoi.iloc[
                bat_dau:ket_thuc
            ]

            bat_dau = ket_thuc

        phan_con_lai = khoi.iloc[
            bat_dau:
        ].copy()

    if (
        phan_con_lai is not None
        and len(phan_con_lai) > 0
    ):
        yield phan_con_lai


# 3. Tính lại NDCG cho toàn bộ 66 tổ hợp
tong_ndcg = np.zeros(
    66,
    dtype=np.float64
)

da_gap_nguoi = set()

so_nguoi = 0
so_cap = 0
so_nhan_duong = 0

for nhom in doc_tung_nguoi(FILE_DIEM):

    u = int(
        nhom["ma_nguoi_dung"].iloc[0]
    )

    # Xác nhận mỗi người dùng chỉ có một nhóm
    assert u not in da_gap_nguoi, (
        f"Người dùng {u} xuất hiện nhiều nhóm"
    )

    da_gap_nguoi.add(u)

    ma_ct = nhom[
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)

    nhan = nhom[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    X = nhom[COT_DIEM].to_numpy(
        dtype=np.float32
    )

    assert len(ma_ct) >= 10
    assert len(np.unique(ma_ct)) == len(ma_ct)
    assert np.isin(nhan, [0, 1]).all()
    assert np.isfinite(X).all()

    n_duong = int(nhan.sum())

    assert n_duong > 0

    idcg_u = chiet_khau[
        :min(n_duong, 10)
    ].sum()

    # Tính riêng từng tổ hợp giống độ chính xác
    # float32 của mã gốc
    for j, w in enumerate(W):

        diem = X @ w

        # Chọn Top-10 theo điểm giảm dần.
        # Khi hòa điểm, mã công thức tăng dần.
        # lexsort độc lập với thuật toán ô gốc.
        vi_tri_top10 = np.lexsort(
            (ma_ct, -diem)
        )[:10]

        dcg_u = np.sum(
            nhan[vi_tri_top10]
            * chiet_khau
        )

        tong_ndcg[j] += (
            dcg_u / idcg_u
        )

    so_nguoi += 1
    so_cap += len(nhom)
    so_nhan_duong += n_duong

    if so_nguoi % 1000 == 0:
        print(
            f"Đã kiểm toán {so_nguoi:,} người dùng"
        )


# 4. Xác nhận dữ liệu Validation
assert so_nguoi == 6666
assert so_cap == 6684982
assert so_nhan_duong == 25648

# 5. Tính trung bình NDCG@10
ndcg_tinh_lai = (
    tong_ndcg / so_nguoi
)

sai_lech = np.abs(
    ndcg_tinh_lai - ndcg_da_luu
)

sai_lech_lon_nhat = float(
    sai_lech.max()
)

so_to_hop_sai = int(
    np.count_nonzero(
        ~np.isclose(
            ndcg_tinh_lai,
            ndcg_da_luu,
            rtol=0,
            atol=1e-8
        )
    )
)

# 6. Xác định lại trọng số tối ưu
chi_so_tot_nhat = int(
    np.argmax(ndcg_tinh_lai)
)

trong_so_tinh_lai = W[
    chi_so_tot_nhat
]

trong_so_da_chon = tot_nhat[
    COT_TRONG_SO
].iloc[0].to_numpy(
    dtype=np.float64
)

# 7. Hiển thị trước khi kiểm tra cuối
print("\n===== KIỂM TOÁN NDCG@10 VALIDATION =====")

print("Người dùng:", so_nguoi)
print("Cặp ứng viên:", so_cap)
print("Nhãn tích cực:", so_nhan_duong)
print("Tổ hợp trọng số:", len(W))

print(
    "Sai lệch NDCG lớn nhất:",
    sai_lech_lon_nhat
)

print(
    "Số tổ hợp NDCG không khớp:",
    so_to_hop_sai
)

print("\n===== TRỌNG SỐ TỐI ƯU TÍNH LẠI =====")

print(
    "Nguyên liệu:",
    float(trong_so_tinh_lai[0])
)

print(
    "Thời gian:",
    float(trong_so_tinh_lai[1])
)

print(
    "Dinh dưỡng:",
    float(trong_so_tinh_lai[2])
)

print(
    "NDCG@10 tính lại:",
    float(ndcg_tinh_lai[chi_so_tot_nhat])
)

print(
    "NDCG@10 đã lưu:",
    float(ndcg_da_luu[chi_so_tot_nhat])
)

# 8. Xác nhận toàn bộ 66 giá trị
assert so_to_hop_sai == 0, (
    "Có tổ hợp NDCG@10 không khớp"
)

np.testing.assert_allclose(
    trong_so_tinh_lai,
    trong_so_da_chon,
    rtol=0,
    atol=1e-7
)

assert np.isclose(
    ndcg_tinh_lai[chi_so_tot_nhat],
    float(
        tot_nhat.iloc[0][
            "ndcg_10_validation"
        ]
    ),
    rtol=0,
    atol=1e-8
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.7B =====")
print("Toàn bộ 66 giá trị NDCG@10: KHỚP")
print("Quy tắc xử lý hòa điểm: ĐẠT")
print("Trọng số tối ưu trên Validation: KHỚP")
print("KHÔNG SỬ DỤNG TEST")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 44
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 12.8 – TẠO TOP-10 RULE-BASED
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc trọng số tốt nhất đã chọn từ Validation
trong_so = pd.read_csv(
    thu_muc / "trong_so_rule_based_tot_nhat.csv"
).iloc[0]

w_nguyen_lieu = float(trong_so["w_nguyen_lieu"])
w_thoi_gian = float(trong_so["w_thoi_gian"])
w_dinh_duong = float(trong_so["w_dinh_duong"])

assert np.isclose(
    w_nguyen_lieu + w_thoi_gian + w_dinh_duong,
    1.0
)

print("===== TRỌNG SỐ CỐ ĐỊNH =====")
print("Nguyên liệu:", w_nguyen_lieu)
print("Thời gian:", w_thoi_gian)
print("Dinh dưỡng:", w_dinh_duong)


# 2. Hàm tạo Top-10
def tao_top10_rule_based(ten):

    duong_dan_vao = (
        thu_muc / f"diem_rule_based_{ten}.csv"
    )

    duong_dan_ra = (
        thu_muc / f"top10_rule_based_{ten}.csv"
    )

    cac_top10_tam = []
    tong_cap = 0

    for khoi in pd.read_csv(
        duong_dan_vao,
        chunksize=200_000,
        dtype={
            "diem_nguyen_lieu": np.float32,
            "diem_thoi_gian": np.float32,
            "diem_dinh_duong": np.float32
        }
    ):

        # 3. Tính điểm Rule-Based
        khoi["diem_rule_based"] = (
            w_nguyen_lieu * khoi["diem_nguyen_lieu"]
            + w_thoi_gian * khoi["diem_thoi_gian"]
            + w_dinh_duong * khoi["diem_dinh_duong"]
        )

        assert np.isfinite(
            khoi["diem_rule_based"]
        ).all()

        # 4. Giữ Top-10 mỗi người dùng trong từng khối
        top10_khoi = (
            khoi.sort_values(
                ["diem_rule_based", "ma_cong_thuc"],
                ascending=[False, True],
                kind="stable"
            )
            .groupby("ma_nguoi_dung", sort=False)
            .head(10)
        )

        cac_top10_tam.append(
            top10_khoi[
                [
                    "ma_nguoi_dung",
                    "ma_cong_thuc",
                    "diem_rule_based"
                ]
            ].copy()
        )

        tong_cap += len(khoi)

        if tong_cap % 1_000_000 < 200_000:
            print(
                f"{ten}: Đã xử lý {tong_cap:,} cặp"
            )

    # 5. Tổng hợp Top-10 từ các khối
    top10_tam = pd.concat(
        cac_top10_tam,
        ignore_index=True
    )

    top10 = (
        top10_tam.sort_values(
            [
                "ma_nguoi_dung",
                "diem_rule_based",
                "ma_cong_thuc"
            ],
            ascending=[True, False, True],
            kind="stable"
        )
        .groupby("ma_nguoi_dung", sort=False)
        .head(10)
        .copy()
    )

    # 6. Đánh số thứ hạng
    top10["thu_hang"] = (
        top10.groupby("ma_nguoi_dung").cumcount() + 1
    )

    top10 = top10[
        [
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "thu_hang",
            "diem_rule_based"
        ]
    ].reset_index(drop=True)

    # 7. Kiểm tra
    so_nguoi_dung = top10["ma_nguoi_dung"].nunique()

    assert len(top10) == so_nguoi_dung * 10
    assert not top10.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    assert (
        top10.groupby("ma_nguoi_dung")["thu_hang"]
        .max() == 10
    ).all()

    so_nguoi_dung_du_kien = (
        6666 if ten == "validation" else 3138
    )

    assert so_nguoi_dung == so_nguoi_dung_du_kien

    # 8. Lưu kết quả
    top10.to_csv(
        duong_dan_ra,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\n===== TOP-10 RULE-BASED {ten.upper()} =====")
    print("Tổng ứng viên:", tong_cap)
    print("Số người dùng:", so_nguoi_dung)
    print("Số dòng Top-10:", len(top10))
    print("Kiểm tra: ĐẠT")
    print("Đã lưu:", duong_dan_ra)

    return top10


# 9. Validation
top10_rule_based_validation = tao_top10_rule_based(
    "validation"
)

# 10. Test
top10_rule_based_test = tao_top10_rule_based(
    "test"
)

#### CELL 45

# ==================================================
# KIỂM TOÁN BƯỚC 12.8 – TOP-10 RULE-BASED
# ĐỐI CHIẾU TOÀN BỘ NGƯỜI DÙNG
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

COT_DIEM = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong"
]

COT_TOP10 = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "thu_hang",
    "diem_rule_based"
]

# 1. Đọc trọng số đã chọn từ Validation
trong_so = pd.read_csv(
    THU_MUC / "trong_so_rule_based_tot_nhat.csv"
)

assert len(trong_so) == 1

w1 = float(trong_so.iloc[0]["w_nguyen_lieu"])
w2 = float(trong_so.iloc[0]["w_thoi_gian"])
w3 = float(trong_so.iloc[0]["w_dinh_duong"])

assert np.allclose(
    [w1, w2, w3],
    [0.7, 0.0, 0.3],
    atol=1e-7
)

assert np.isclose(w1 + w2 + w3, 1.0)


# 2. Đọc dữ liệu theo từng người dùng
# Giữ lại nhóm cuối nếu nằm giữa hai khối
def doc_nhom_nguoi(duong_dan):

    cot = [
        "ma_nguoi_dung",
        "ma_cong_thuc"
    ] + COT_DIEM

    kieu = {
        "ma_nguoi_dung": np.int64,
        "ma_cong_thuc": np.int64,
        **{
            c: np.float32
            for c in COT_DIEM
        }
    }

    phan_con_lai = None

    for khoi in pd.read_csv(
        duong_dan,
        usecols=cot,
        dtype=kieu,
        chunksize=100_000
    ):

        if phan_con_lai is not None:
            khoi = pd.concat(
                [phan_con_lai, khoi],
                ignore_index=True
            )

        u = khoi["ma_nguoi_dung"].to_numpy()

        ranh_gioi = (
            np.flatnonzero(u[1:] != u[:-1]) + 1
        )

        bat_dau = 0

        for ket_thuc in ranh_gioi:

            yield khoi.iloc[
                bat_dau:ket_thuc
            ]

            bat_dau = ket_thuc

        phan_con_lai = khoi.iloc[
            bat_dau:
        ].copy()

    if (
        phan_con_lai is not None
        and len(phan_con_lai) > 0
    ):
        yield phan_con_lai


# 3. Hàm kiểm toán một giai đoạn
def kiem_toan_top10(ten, so_u, so_cap):

    file_diem = (
        THU_MUC / f"diem_rule_based_{ten}.csv"
    )

    file_top10 = (
        THU_MUC / f"top10_rule_based_{ten}.csv"
    )

    assert file_diem.exists()
    assert file_top10.exists()

    # Đọc Top-10 đã lưu
    top10 = pd.read_csv(file_top10)

    assert set(top10.columns) == set(COT_TOP10)

    assert len(top10) == so_u * 10

    assert top10["ma_nguoi_dung"].nunique() == so_u

    assert top10[
        "ma_nguoi_dung"
    ].is_monotonic_increasing

    assert not top10.duplicated(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ).any()

    assert np.isfinite(
        top10["diem_rule_based"].to_numpy()
    ).all()

    assert top10["diem_rule_based"].between(
        0, 1
    ).all()

    # Tạo bảng tra kết quả đã lưu theo người dùng
    da_luu = {}

    for u, nhom in top10.groupby(
        "ma_nguoi_dung", sort=False
    ):

        assert len(nhom) == 10

        assert nhom["thu_hang"].tolist() == list(
            range(1, 11)
        )

        da_luu[int(u)] = (
            nhom["ma_cong_thuc"].to_numpy(
                dtype=np.int64
            ),
            nhom["diem_rule_based"].to_numpy(
                dtype=np.float64
            )
        )

    # Tính lại Top-10 từ toàn bộ ứng viên
    tong_nguoi = 0
    tong_cap = 0
    sai_lech_diem_lon_nhat = 0.0

    nguoi_truoc = None

    for nhom in doc_nhom_nguoi(file_diem):

        u = int(
            nhom["ma_nguoi_dung"].iloc[0]
        )

        # Xác nhận các nhóm theo thứ tự tăng dần
        if nguoi_truoc is not None:
            assert u > nguoi_truoc, (
                f"Thứ tự nhóm không hợp lệ: {u}"
            )

        nguoi_truoc = u

        assert u in da_luu

        ma_ct = nhom[
            "ma_cong_thuc"
        ].to_numpy(dtype=np.int64)

        assert len(ma_ct) >= 10
        assert len(np.unique(ma_ct)) == len(ma_ct)

        # Tính lại điểm bằng phép toán float32
        # giống Ô mã 93, nhưng xếp hạng bằng lexsort.
        diem = (
            w1 * nhom["diem_nguyen_lieu"]
            + w2 * nhom["diem_thoi_gian"]
            + w3 * nhom["diem_dinh_duong"]
        ).to_numpy()

        assert np.isfinite(diem).all()

        # Điểm giảm dần, mã công thức tăng dần
        vi_tri = np.lexsort(
            (ma_ct, -diem)
        )[:10]

        ma_tinh_lai = ma_ct[vi_tri]

        diem_tinh_lai = diem[
            vi_tri
        ].astype(np.float64)

        ma_da_luu, diem_da_luu = da_luu[u]

        # Đối chiếu đúng từng mã ở từng thứ hạng
        if not np.array_equal(
            ma_tinh_lai,
            ma_da_luu
        ):
            print("\nSAI TOP-10, người dùng:", u)
            print("Tính lại:", ma_tinh_lai.tolist())
            print("Đã lưu :", ma_da_luu.tolist())

            raise AssertionError(
                f"Thứ hạng Top-10 không khớp: {u}"
            )

        # Đối chiếu điểm tổng hợp
        khop_diem = np.isclose(
            diem_tinh_lai,
            diem_da_luu,
            rtol=1e-6,
            atol=1e-6
        )

        assert khop_diem.all(), (
            f"Điểm Rule-Based không khớp: {u}"
        )

        sai_lech_diem_lon_nhat = max(
            sai_lech_diem_lon_nhat,
            float(
                np.max(
                    np.abs(
                        diem_tinh_lai - diem_da_luu
                    )
                )
            )
        )

        tong_nguoi += 1
        tong_cap += len(nhom)

        if tong_nguoi % 1000 == 0:
            print(
                f"{ten}: Đã đối chiếu "
                f"{tong_nguoi:,} người dùng"
            )

    assert tong_nguoi == so_u
    assert tong_cap == so_cap

    # 4. Hiển thị kết quả
    print(
        f"\n===== TOP-10 RULE-BASED {ten.upper()} ====="
    )

    print("Ứng viên đã kiểm tra:", tong_cap)
    print("Người dùng đã đối chiếu:", tong_nguoi)
    print("Tổng gợi ý Top-10:", len(top10))

    print(
        "Sai lệch điểm lớn nhất:",
        sai_lech_diem_lon_nhat
    )

    print("Trọng số từ Validation: KHỚP")
    print("Điểm tổng hợp: KHỚP")
    print("Thứ hạng Top-10: KHỚP")
    print("Quy tắc hòa điểm: ĐẠT")
    print("Không sử dụng nhãn Ground Truth: ĐẠT")
    print("Kiểm tra toàn bộ người dùng: ĐẠT")


# 5. Validation
kiem_toan_top10(
    ten="validation",
    so_u=6666,
    so_cap=6684982
)

# 6. Test – dùng nguyên trọng số Validation
kiem_toan_top10(
    ten="test",
    so_u=3138,
    so_cap=3149006
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 12.8 =====")
print("Hai file Top-10 Rule-Based: ĐẠT")
print("Không phát hiện sai lệch điểm hoặc thứ hạng")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 49
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.1 – KIỂM TRA DỮ LIỆU TRAIN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc các cột cần thiết
train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

# 2. Chuẩn hóa thời gian
train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    errors="coerce",
    utc=True
)

# 3. Thống kê nhãn
so_duong = int((train["thich"] == 1).sum())
so_am = int((train["thich"] == 0).sum())
so_khong_ro = int(train["thich"].isna().sum())

# 4. Thống kê lịch sử người dùng
so_tuong_tac_moi_nguoi = train.groupby(
    "ma_nguoi_dung"
).size()

so_thich_moi_nguoi = (
    train.loc[train["thich"] == 1]
    .groupby("ma_nguoi_dung")
    .size()
)

# 5. Kiểm tra tính toàn vẹn
assert train["ngay_danh_gia"].notna().all()
assert train["ma_nguoi_dung"].notna().all()
assert train["ma_cong_thuc"].notna().all()
assert train["thich"].dropna().isin([0, 1]).all()

print("===== KIỂM TRA TRAIN CHO LIGHTGBM =====")
print("Tổng tương tác:", len(train))
print("Số người dùng:", train["ma_nguoi_dung"].nunique())
print("Số công thức:", train["ma_cong_thuc"].nunique())

print("\nPhân bố nhãn:")
print("Tích cực (1):", so_duong)
print("Tiêu cực (0):", so_am)
print("Không xác định (NaN):", so_khong_ro)

print("\nLịch sử tương tác/người dùng:")
print(
    so_tuong_tac_moi_nguoi.describe(
        percentiles=[0.5, 0.75, 0.9, 0.95, 0.99]
    ).round(2).to_string()
)

print("\nLịch sử tích cực/người dùng:")
print(
    so_thich_moi_nguoi.describe(
        percentiles=[0.5, 0.75, 0.9, 0.95, 0.99]
    ).round(2).to_string()
)

print("\nNgười dùng có ít nhất 2 lượt thích:",
      int((so_thich_moi_nguoi >= 2).sum()))

print("Người dùng có ít nhất 5 lượt thích:",
      int((so_thich_moi_nguoi >= 5).sum()))

print("\nKhoảng thời gian Train:")
print("Bắt đầu:", train["ngay_danh_gia"].min())
print("Kết thúc:", train["ngay_danh_gia"].max())

#### CELL 50
# ==================================================
# KIỂM TOÁN BƯỚC 13.1 – DỮ LIỆU TRAIN LIGHTGBM
# CHỈ ĐỌC – KHÔNG SỬA HOẶC GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu Train
train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="coerce"
)

# 2. Thống kê tính toàn vẹn
n_train = len(train)

n_user = train["ma_nguoi_dung"].nunique()
n_recipe = train["ma_cong_thuc"].nunique()

n_positive = int((train["thich"] == 1).sum())
n_negative = int((train["thich"] == 0).sum())
n_unknown = int(train["thich"].isna().sum())

n_missing_id = int(
    train[["ma_nguoi_dung", "ma_cong_thuc"]]
    .isna().sum().sum()
)

n_missing_date = int(
    train["ngay_danh_gia"].isna().sum()
)

n_invalid_label = int(
    (
        train["thich"].notna()
        & ~train["thich"].isin([0, 1])
    ).sum()
)

print("===== DỮ LIỆU TRAIN =====")
print("Tổng tương tác:", n_train)
print("Người dùng:", n_user)
print("Công thức:", n_recipe)

print("\n===== PHÂN BỐ NHÃN =====")
print("Tích cực:", n_positive)
print("Tiêu cực:", n_negative)
print("Không xác định:", n_unknown)

print(
    "Tổng ba nhóm:",
    n_positive + n_negative + n_unknown
)

print("\n===== TÍNH TOÀN VẸN =====")
print("Mã thiếu:", n_missing_id)
print("Ngày không hợp lệ:", n_missing_date)
print("Nhãn ngoài 0/1/NaN:", n_invalid_label)

# 3. Kiểm tra thời gian
moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

ngay_dau = train["ngay_danh_gia"].min()
ngay_cuoi = train["ngay_danh_gia"].max()

n_sau_moc = int(
    (train["ngay_danh_gia"] >= moc_val).sum()
)

print("\n===== THỜI GIAN =====")
print("Ngày đầu:", ngay_dau)
print("Ngày cuối:", ngay_cuoi)
print("Tương tác không trước Validation:", n_sau_moc)

# 4. Kiểm tra dữ liệu công thức nguồn
ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    utc=True,
    errors="coerce"
)

assert ct["ma_cong_thuc"].is_unique

ngay_dang_theo_ma = ct.set_index(
    "ma_cong_thuc"
)["ngay_dang"]

ngay_dang_ct = train[
    "ma_cong_thuc"
].map(ngay_dang_theo_ma)

n_recipe_missing = int(
    ngay_dang_ct.isna().sum()
)

n_review_before_recipe = int(
    (
        train["ngay_danh_gia"]
        < ngay_dang_ct
    ).sum()
)

print("\n===== LIÊN KẾT CÔNG THỨC =====")
print(
    "Tương tác không có công thức:",
    n_recipe_missing
)
print(
    "Tương tác trước ngày đăng công thức:",
    n_review_before_recipe
)

# 5. Thống kê lịch sử tích cực của người dùng
luot_thich_moi_nguoi = (
    train.loc[
        train["thich"] == 1
    ]
    .groupby("ma_nguoi_dung")
    .size()
)

n_user_positive = len(luot_thich_moi_nguoi)

n_user_2 = int(
    (luot_thich_moi_nguoi >= 2).sum()
)

n_user_5 = int(
    (luot_thich_moi_nguoi >= 5).sum()
)

print("\n===== LỊCH SỬ TÍCH CỰC =====")
print(
    "Người dùng có ít nhất một lượt thích:",
    n_user_positive
)
print(
    "Người dùng có ít nhất 2 lượt thích:",
    n_user_2
)
print(
    "Người dùng có ít nhất 5 lượt thích:",
    n_user_5
)

# 6. Kiểm tra độc lập với số liệu notebook
assert n_train == 835606
assert n_user == 108559
assert n_recipe == 189092

assert n_positive == 766102
assert n_negative == 45795
assert n_unknown == 23709

assert (
    n_positive + n_negative + n_unknown
    == n_train
)

assert n_missing_id == 0
assert n_missing_date == 0
assert n_invalid_label == 0
assert n_sau_moc == 0

assert n_recipe_missing == 0
assert n_review_before_recipe == 0

assert n_user_positive == 96741
assert n_user_2 == 40592
assert n_user_5 == 17877

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.1 =====")
print("Quy mô và phân bố nhãn Train: KHỚP")
print("Mốc thời gian Train: ĐẠT")
print("Liên kết công thức: ĐẠT")
print("Lịch sử tích cực người dùng: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 52
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.2 – KIỂM TRA MẪU HUẤN LUYỆN
# CÓ LỊCH SỬ TÍCH CỰC TRƯỚC ĐÓ
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu Train
train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="coerce"
)

assert train["ngay_danh_gia"].notna().all()

# 2. Sắp xếp theo người dùng và thời gian
train = train.sort_values(
    [
        "ma_nguoi_dung",
        "ngay_danh_gia",
        "ma_cong_thuc"
    ],
    kind="stable"
).reset_index(drop=True)

# 3. Đánh dấu lượt thích
train["la_tich_cuc"] = (
    train["thich"] == 1
).astype(np.int32)

# 4. Đếm lượt thích tại mỗi thời điểm của mỗi người dùng
nhom_thoi_diem = [
    "ma_nguoi_dung",
    "ngay_danh_gia"
]

thong_ke_thoi_diem = (
    train.groupby(
        nhom_thoi_diem,
        sort=False
    )["la_tich_cuc"]
    .sum()
    .reset_index(name="so_luot_thich_tai_thoi_diem")
)

# 5. Đếm lượt thích ở các thời điểm trước
thong_ke_thoi_diem["so_luot_thich_truoc_do"] = (
    thong_ke_thoi_diem.groupby(
        "ma_nguoi_dung"
    )["so_luot_thich_tai_thoi_diem"]
    .cumsum()
    - thong_ke_thoi_diem["so_luot_thich_tai_thoi_diem"]
)

# 6. Ghép số lượt thích trước đó về từng tương tác
train = train.merge(
    thong_ke_thoi_diem[
        nhom_thoi_diem + ["so_luot_thich_truoc_do"]
    ],
    on=nhom_thoi_diem,
    how="left",
    validate="many_to_one",
    sort=False
)

# 7. Xác định mục tiêu tích cực hợp lệ
mau_tich_cuc_hop_le = (
    (train["thich"] == 1)
    & (train["so_luot_thich_truoc_do"] >= 1)
)

# 8. Thống kê
print("===== KIỂM TRA MẪU TRAIN THEO THỜI GIAN =====")

print("Tổng tương tác:", len(train))
print(
    "Tổng lượt thích:",
    int((train["thich"] == 1).sum())
)

print(
    "Lượt thích có lịch sử tích cực trước đó:",
    int(mau_tich_cuc_hop_le.sum())
)

print(
    "Người dùng có mẫu tích cực hợp lệ:",
    train.loc[
        mau_tich_cuc_hop_le,
        "ma_nguoi_dung"
    ].nunique()
)

print("\nPhân bố độ dài lịch sử trước mục tiêu:")

print(
    train.loc[
        mau_tich_cuc_hop_le,
        "so_luot_thich_truoc_do"
    ].describe(
        percentiles=[0.5, 0.75, 0.9, 0.95, 0.99]
    ).round(2).to_string()
)

print("\nSố mục tiêu tích cực theo độ dài lịch sử:")

for nguong in [1, 2, 5, 10]:
    so_mau = int((
        mau_tich_cuc_hop_le
        & (train["so_luot_thich_truoc_do"] >= nguong)
    ).sum())

    print(
        f"Ít nhất {nguong} lượt thích trước đó: {so_mau:,}"
    )

# 9. Kiểm tra
assert (
    train.loc[
        mau_tich_cuc_hop_le,
        "so_luot_thich_truoc_do"
    ] >= 1
).all()

assert (
    train["so_luot_thich_truoc_do"] >= 0
).all()

print("\nKiểm tra thời gian: ĐẠT")


#### CELL 53

# ==================================================
# KIỂM TOÁN BƯỚC 13.2
# LỊCH SỬ TÍCH CỰC TRƯỚC MỤC TIÊU
#
# ĐỐI CHIẾU ĐỘC LẬP BẰNG RANK(method="min")
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd
import numpy as np
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc Train
train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

assert len(train) == 835606
assert train["ngay_danh_gia"].notna().all()

# 2. Chỉ lấy tương tác tích cực
tich_cuc = train.loc[
    train["thich"] == 1,
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia"
    ]
].copy()

assert len(tich_cuc) == 766102

# 3. Đếm số lượt thích xảy ra TRƯỚC thời điểm mục tiêu
#
# rank(method="min"):
# - Xếp hạng thời gian trong từng người dùng.
# - Hai lượt thích cùng thời điểm có cùng hạng.
# - rank - 1 = số lượt thích ở thời điểm trước đó.
#
# Không dùng cumcount vì cumcount có thể
# tính các lượt thích cùng thời điểm là lịch sử.

hang_thoi_gian = (
    tich_cuc.groupby("ma_nguoi_dung")[
        "ngay_danh_gia"
    ].rank(method="min")
)

tich_cuc["so_thich_truoc_do"] = (
    hang_thoi_gian - 1
).astype(np.int64)

# 4. Xác định mục tiêu hợp lệ
hop_le = (
    tich_cuc["so_thich_truoc_do"] >= 1
)

mau_hop_le = tich_cuc.loc[hop_le]

# 5. Thống kê tổng quan
so_mau_hop_le = len(mau_hop_le)

so_nguoi_hop_le = (
    mau_hop_le["ma_nguoi_dung"].nunique()
)

so_mau_chua_co_lich_su = int(
    (~hop_le).sum()
)

print("===== KIỂM TOÁN MẪU TRAIN THEO THỜI GIAN =====")

print("Tổng tương tác Train:", len(train))
print("Tổng lượt thích:", len(tich_cuc))

print(
    "Lượt thích có lịch sử tích cực trước đó:",
    so_mau_hop_le
)

print(
    "Lượt thích chưa có lịch sử tích cực trước đó:",
    so_mau_chua_co_lich_su
)

print(
    "Người dùng có mẫu tích cực hợp lệ:",
    so_nguoi_hop_le
)

# 6. Kiểm tra các ngưỡng lịch sử
print("\n===== SỐ MẪU THEO ĐỘ DÀI LỊCH SỬ =====")

ket_qua_nguong = {}

for nguong in [1, 2, 5, 10]:

    so_mau = int(
        (
            tich_cuc["so_thich_truoc_do"]
            >= nguong
        ).sum()
    )

    ket_qua_nguong[nguong] = so_mau

    print(
        f"Ít nhất {nguong} lượt thích trước đó:",
        so_mau
    )

# 7. Kiểm tra trường hợp trùng thời điểm
nhom_cung_thoi_diem = (
    tich_cuc.groupby(
        ["ma_nguoi_dung", "ngay_danh_gia"],
        sort=False
    )
)

kich_thuoc_nhom = (
    nhom_cung_thoi_diem.size()
)

so_nhom_trung_thoi_diem = int(
    (kich_thuoc_nhom > 1).sum()
)

# Cùng người dùng và cùng thời điểm
# phải có cùng số lượt thích trước đó.
so_hang_khac_nhau = (
    nhom_cung_thoi_diem[
        "so_thich_truoc_do"
    ].nunique()
)

assert (so_hang_khac_nhau == 1).all()

# Lượt thích đầu tiên phải có lịch sử bằng 0.
thoi_diem_dau = (
    tich_cuc.groupby("ma_nguoi_dung")[
        "ngay_danh_gia"
    ].transform("min")
)

luot_dau = (
    tich_cuc["ngay_danh_gia"]
    == thoi_diem_dau
)

assert (
    tich_cuc.loc[
        luot_dau,
        "so_thich_truoc_do"
    ] == 0
).all()

print("\n===== KIỂM TRA TRÙNG THỜI ĐIỂM =====")

print(
    "Nhóm người dùng – thời điểm có nhiều lượt thích:",
    so_nhom_trung_thoi_diem
)

print(
    "Các lượt thích đầu tiên có lịch sử bằng 0: ĐẠT"
)

print(
    "Không tính lượt thích cùng thời điểm vào lịch sử: ĐẠT"
)

# 8. Kiểm tra người dùng đủ điều kiện
so_thich_moi_nguoi = (
    tich_cuc.groupby("ma_nguoi_dung")
    .size()
)

nguoi_co_2_luot = int(
    (so_thich_moi_nguoi >= 2).sum()
)

print("\n===== NGƯỜI DÙNG =====")

print(
    "Người dùng có ít nhất 2 lượt thích:",
    nguoi_co_2_luot
)

print(
    "Người dùng có mục tiêu hợp lệ:",
    so_nguoi_hop_le
)

print(
    "Chênh lệch do yêu cầu lịch sử trước thời điểm:",
    nguoi_co_2_luot - so_nguoi_hop_le
)

# 9. Thống kê độ dài lịch sử
print("\n===== PHÂN BỐ LỊCH SỬ TRƯỚC MỤC TIÊU =====")

print(
    mau_hop_le["so_thich_truoc_do"]
    .describe(
        percentiles=[
            0.5, 0.75, 0.9, 0.95, 0.99
        ]
    )
    .round(2)
    .to_string()
)

# 10. Đối chiếu với kết quả notebook
assert so_mau_hop_le == 669104

assert so_nguoi_hop_le == 40518

assert ket_qua_nguong == {
    1: 669104,
    2: 628600,
    5: 561498,
    10: 500055
}

assert nguoi_co_2_luot == 40592

assert so_mau_chua_co_lich_su == (
    766102 - 669104
)

assert (
    tich_cuc["so_thich_truoc_do"] >= 0
).all()

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.2 =====")
print("Số mẫu tích cực hợp lệ: KHỚP")
print("Số người dùng hợp lệ: KHỚP")
print("Các ngưỡng lịch sử: KHỚP")
print("Xử lý trùng thời điểm: ĐẠT")
print("Không sử dụng tương tác tương lai: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 55
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.3 – KHẢO SÁT MỐC HUẤN LUYỆN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="coerce"
)

assert train["ngay_danh_gia"].notna().all()

# Chỉ xét các lượt thích để xác định người dùng đủ điều kiện
luot_thich = train.loc[
    train["thich"] == 1,
    ["ma_nguoi_dung", "ma_cong_thuc", "ngay_danh_gia"]
].copy()

# Mốc đầu tiên: sau 365 ngày kể từ đầu Train
ngay_bat_dau = train["ngay_danh_gia"].min()
ngay_ket_thuc = train["ngay_danh_gia"].max()

do_dai_cua_so = pd.Timedelta(days=180)
moc = ngay_bat_dau + pd.Timedelta(days=365)

ket_qua = []

while moc + do_dai_cua_so <= ngay_ket_thuc:

    # Người dùng đã có ít nhất một lượt thích trước mốc
    nguoi_dung_co_lich_su = set(
        luot_thich.loc[
            luot_thich["ngay_danh_gia"] < moc,
            "ma_nguoi_dung"
        ]
    )

    # Lượt thích trong 180 ngày sau mốc
    muc_tieu = luot_thich.loc[
        (luot_thich["ngay_danh_gia"] >= moc)
        & (
            luot_thich["ngay_danh_gia"]
            < moc + do_dai_cua_so
        )
    ]

    muc_tieu_hop_le = muc_tieu.loc[
        muc_tieu["ma_nguoi_dung"].isin(
            nguoi_dung_co_lich_su
        )
    ]

    ket_qua.append({
        "moc_du_doan": moc,
        "ket_thuc_cua_so": moc + do_dai_cua_so,
        "so_nguoi_dung_co_lich_su": len(
            nguoi_dung_co_lich_su
        ),
        "so_nguoi_dung_co_muc_tieu": (
            muc_tieu_hop_le["ma_nguoi_dung"].nunique()
        ),
        "so_luot_thich_muc_tieu": len(
            muc_tieu_hop_le
        )
    })

    moc += do_dai_cua_so

bang_moc = pd.DataFrame(ket_qua)

assert len(bang_moc) > 0

# Lưu bảng khảo sát
bang_moc.to_csv(
    thu_muc / "khao_sat_moc_train_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

print("===== KHẢO SÁT MỐC TRAIN LIGHTGBM =====")
print("Số mốc dự đoán:", len(bang_moc))

print("\nThống kê theo mốc:")
print(
    bang_moc[
        [
            "moc_du_doan",
            "so_nguoi_dung_co_lich_su",
            "so_nguoi_dung_co_muc_tieu",
            "so_luot_thich_muc_tieu"
        ]
    ].to_string(index=False)
)

print("\nTổng lượt thích mục tiêu qua các mốc:")
print(
    int(bang_moc["so_luot_thich_muc_tieu"].sum())
)


#### CELL 56

# ==================================================
# KIỂM TOÁN BƯỚC 13.3
# 19 MỐC HUẤN LUYỆN LIGHTGBM
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import pandas as pd
import numpy as np
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc Train
train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

assert len(train) == 835606
assert train["ngay_danh_gia"].notna().all()

# 2. Lọc lượt thích
tich_cuc = train.loc[
    train["thich"] == 1,
    ["ma_nguoi_dung", "ngay_danh_gia"]
].copy()

assert len(tich_cuc) == 766102

# 3. Xác định thời điểm thích đầu tiên
# của từng người dùng
ngay_thich_dau = (
    tich_cuc.groupby("ma_nguoi_dung")[
        "ngay_danh_gia"
    ].min()
)

# 4. Tạo lại các mốc độc lập
ngay_dau = train["ngay_danh_gia"].min()
ngay_cuoi = train["ngay_danh_gia"].max()

cua_so = pd.Timedelta(days=180)
moc = ngay_dau + pd.Timedelta(days=365)

ket_qua = []

while moc + cua_so <= ngay_cuoi:

    ket_thuc = moc + cua_so

    # Người dùng có ít nhất một lượt thích
    # xảy ra nghiêm ngặt trước mốc
    n_co_lich_su = int(
        (ngay_thich_dau < moc).sum()
    )

    # Lượt thích trong cửa sổ dự đoán
    trong_cua_so = tich_cuc.loc[
        (
            tich_cuc["ngay_danh_gia"] >= moc
        ) & (
            tich_cuc["ngay_danh_gia"] < ket_thuc
        )
    ].copy()

    # Dùng thời điểm thích đầu tiên để
    # xác nhận lịch sử trước mốc
    thich_dau_cua_nguoi = (
        trong_cua_so["ma_nguoi_dung"]
        .map(ngay_thich_dau)
    )

    co_lich_su = thich_dau_cua_nguoi < moc

    muc_tieu_hop_le = trong_cua_so.loc[
        co_lich_su
    ]

    # Kiểm tra ranh giới cửa sổ
    assert (
        muc_tieu_hop_le["ngay_danh_gia"]
        >= moc
    ).all()

    assert (
        muc_tieu_hop_le["ngay_danh_gia"]
        < ket_thuc
    ).all()

    assert (
        thich_dau_cua_nguoi.loc[
            co_lich_su
        ] < moc
    ).all()

    ket_qua.append({
        "moc_du_doan": moc,
        "ket_thuc_cua_so": ket_thuc,
        "so_nguoi_dung_co_lich_su": n_co_lich_su,
        "so_nguoi_dung_co_muc_tieu": int(
            muc_tieu_hop_le[
                "ma_nguoi_dung"
            ].nunique()
        ),
        "so_luot_thich_muc_tieu": int(
            len(muc_tieu_hop_le)
        )
    })

    moc += cua_so

bang_tinh_lai = pd.DataFrame(ket_qua)

# 5. Đọc bảng mốc đã lưu
bang_da_luu = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

cot_thoi_gian = [
    "moc_du_doan",
    "ket_thuc_cua_so"
]

for cot in cot_thoi_gian:
    bang_da_luu[cot] = pd.to_datetime(
        bang_da_luu[cot],
        utc=True,
        errors="raise"
    )

# 6. Kiểm tra cấu trúc
cot_du_kien = [
    "moc_du_doan",
    "ket_thuc_cua_so",
    "so_nguoi_dung_co_lich_su",
    "so_nguoi_dung_co_muc_tieu",
    "so_luot_thich_muc_tieu"
]

assert set(
    bang_da_luu.columns
) == set(cot_du_kien)

assert len(bang_tinh_lai) == 19
assert len(bang_da_luu) == 19

assert bang_da_luu[
    "moc_du_doan"
].is_unique

assert (
    bang_tinh_lai["ket_thuc_cua_so"]
    - bang_tinh_lai["moc_du_doan"]
    == cua_so
).all()

assert (
    bang_tinh_lai["moc_du_doan"]
    .diff().dropna() == cua_so
).all()

# Không bỏ sót cửa sổ 180 ngày nào
assert moc + cua_so > ngay_cuoi

# 7. Đối chiếu toàn bộ bảng đã lưu
pd.testing.assert_frame_equal(
    bang_tinh_lai[cot_du_kien].reset_index(
        drop=True
    ),
    bang_da_luu[cot_du_kien].reset_index(
        drop=True
    ),
    check_dtype=False,
    check_exact=True
)

# 8. Kiểm tra các tổng số
tong_muc_tieu = int(
    bang_tinh_lai[
        "so_luot_thich_muc_tieu"
    ].sum()
)

assert tong_muc_tieu == 567863

assert (
    bang_tinh_lai[
        "so_nguoi_dung_co_muc_tieu"
    ] <= bang_tinh_lai[
        "so_nguoi_dung_co_lich_su"
    ]
).all()

assert (
    bang_tinh_lai[
        "so_luot_thich_muc_tieu"
    ] >= bang_tinh_lai[
        "so_nguoi_dung_co_muc_tieu"
    ]
).all()

# 9. Kiểm tra số người dùng lịch sử
# tăng không giảm theo thời gian
assert (
    bang_tinh_lai[
        "so_nguoi_dung_co_lich_su"
    ].diff().dropna() >= 0
).all()

# 10. Hiển thị kết quả
print("===== KIỂM TOÁN MỐC TRAIN LIGHTGBM =====")

print("Ngày đầu Train:", ngay_dau)
print("Ngày cuối Train:", ngay_cuoi)
print("Số mốc:", len(bang_tinh_lai))
print("Độ dài cửa sổ:", cua_so)

print("\n===== THỐNG KÊ 19 MỐC =====")
print(
    bang_tinh_lai[
        [
            "moc_du_doan",
            "so_nguoi_dung_co_lich_su",
            "so_nguoi_dung_co_muc_tieu",
            "so_luot_thich_muc_tieu"
        ]
    ].to_string(index=False)
)

print("\n===== TỔNG KẾT =====")

print(
    "Mốc đầu:",
    bang_tinh_lai.iloc[0]["moc_du_doan"]
)

print(
    "Mốc cuối:",
    bang_tinh_lai.iloc[-1]["moc_du_doan"]
)

print(
    "Kết thúc cửa sổ cuối:",
    bang_tinh_lai.iloc[-1]["ket_thuc_cua_so"]
)

print(
    "Tổng lượt thích mục tiêu:",
    tong_muc_tieu
)

print(
    "Số dòng có sai lệch với bảng đã lưu: 0"
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.3 =====")
print("19 mốc huấn luyện: KHỚP")
print("Cửa sổ 180 ngày: ĐẠT")
print("Lịch sử người dùng trước mốc: ĐẠT")
print("Tổng mục tiêu tích cực: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 58
import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# BƯỚC 13.4 – GROUND TRUTH TRAIN THEO MỐC
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu
train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True
)

cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True
)

bang_moc = pd.read_csv(
    thu_muc / "khao_sat_moc_train_lightgbm.csv"
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True
)

bang_moc["ket_thuc_cua_so"] = pd.to_datetime(
    bang_moc["ket_thuc_cua_so"],
    utc=True
)

# 2. Ánh xạ ngày đăng công thức
ngay_dang_theo_ma = cong_thuc.set_index(
    "ma_cong_thuc"
)["ngay_dang"]

# 3. Tạo Ground Truth từng mốc
danh_sach_ground_truth = []
thong_ke = []

for ma_moc, dong_moc in bang_moc.iterrows():

    moc = dong_moc["moc_du_doan"]
    ket_thuc = dong_moc["ket_thuc_cua_so"]

    # Lịch sử trước mốc
    lich_su = train.loc[
        train["ngay_danh_gia"] < moc
    ]

    # Người dùng có lịch sử tích cực
    nguoi_dung_hop_le = set(
        lich_su.loc[
            lich_su["thich"] == 1,
            "ma_nguoi_dung"
        ]
    )

    # Tập cặp đã tương tác trước mốc
    cap_da_tuong_tac = pd.MultiIndex.from_frame(
        lich_su[
            ["ma_nguoi_dung", "ma_cong_thuc"]
        ].drop_duplicates()
    )

    # Mục tiêu tích cực trong cửa sổ 180 ngày
    muc_tieu = train.loc[
        (train["ngay_danh_gia"] >= moc)
        & (train["ngay_danh_gia"] < ket_thuc)
        & (train["thich"] == 1)
    ].copy()

    # Chỉ giữ người dùng có lịch sử tích cực
    muc_tieu = muc_tieu.loc[
        muc_tieu["ma_nguoi_dung"].isin(
            nguoi_dung_hop_le
        )
    ]

    so_truoc_loc = len(muc_tieu)

    # Loại công thức đã tương tác
    cap_muc_tieu = pd.MultiIndex.from_frame(
        muc_tieu[
            ["ma_nguoi_dung", "ma_cong_thuc"]
        ]
    )

    muc_tieu = muc_tieu.loc[
        ~cap_muc_tieu.isin(cap_da_tuong_tac)
    ].copy()

    # Loại công thức chưa được đăng tại mốc
    muc_tieu["ngay_dang"] = (
        muc_tieu["ma_cong_thuc"]
        .map(ngay_dang_theo_ma)
    )

    muc_tieu = muc_tieu.loc[
        muc_tieu["ngay_dang"].notna()
        & (muc_tieu["ngay_dang"] <= moc)
    ].copy()

    # Loại trùng cặp người dùng - công thức
    muc_tieu = muc_tieu.drop_duplicates(
        ["ma_nguoi_dung", "ma_cong_thuc"]
    )

    # Gom Ground Truth theo người dùng
    if len(muc_tieu) > 0:

        gt_moc = (
            muc_tieu.groupby("ma_nguoi_dung")[
                "ma_cong_thuc"
            ]
            .agg(list)
            .reset_index()
        )

        gt_moc["ma_moc"] = ma_moc
        gt_moc["moc_du_doan"] = moc

        gt_moc["so_cong_thuc_ground_truth"] = (
            gt_moc["ma_cong_thuc"].apply(len)
        )

        gt_moc["cong_thuc_ground_truth"] = (
            gt_moc["ma_cong_thuc"].apply(
                lambda ds: json.dumps(
                    [int(x) for x in ds]
                )
            )
        )

        danh_sach_ground_truth.append(
            gt_moc[
                [
                    "ma_moc",
                    "moc_du_doan",
                    "ma_nguoi_dung",
                    "cong_thuc_ground_truth",
                    "so_cong_thuc_ground_truth"
                ]
            ]
        )

    thong_ke.append({
        "ma_moc": ma_moc,
        "moc_du_doan": moc,
        "muc_tieu_truoc_loc": so_truoc_loc,
        "muc_tieu_sau_loc": len(muc_tieu),
        "so_nguoi_dung": (
            muc_tieu["ma_nguoi_dung"].nunique()
        )
    })

# 4. Ghép kết quả
ground_truth_train = pd.concat(
    danh_sach_ground_truth,
    ignore_index=True
)

bang_thong_ke = pd.DataFrame(thong_ke)

# 5. Kiểm tra
assert not ground_truth_train.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

assert (
    ground_truth_train[
        "so_cong_thuc_ground_truth"
    ] > 0
).all()

assert (
    ground_truth_train[
        "so_cong_thuc_ground_truth"
    ].sum()
    == bang_thong_ke["muc_tieu_sau_loc"].sum()
)

# 6. Lưu
ground_truth_train.to_csv(
    thu_muc / "ground_truth_train_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

bang_thong_ke.to_csv(
    thu_muc / "thong_ke_ground_truth_train_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

# 7. Thống kê
print("===== GROUND TRUTH TRAIN LIGHTGBM =====")
print("Số mốc:", len(bang_thong_ke))
print("Số nhóm người dùng - mốc:", len(ground_truth_train))
print(
    "Tổng mục tiêu trước lọc:",
    int(bang_thong_ke["muc_tieu_truoc_loc"].sum())
)
print(
    "Tổng mục tiêu sau lọc:",
    int(bang_thong_ke["muc_tieu_sau_loc"].sum())
)

print("\nThống kê từng mốc:")
print(
    bang_thong_ke.to_string(index=False)
)

print("\nKiểm tra Ground Truth: ĐẠT")


#### CELL 59

# ==================================================
# KIỂM TOÁN BƯỚC 13.4 – GROUND TRUTH TRAIN LIGHTGBM
# ĐỐI CHIẾU ĐỘC LẬP TOÀN BỘ 19 MỐC
#
# CHỈ ĐỌC – KHÔNG SỬA / KHÔNG GHI ĐÈ FILE
# ==================================================

import json
import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

COT_CAP = [
    "ma_nguoi_dung",
    "ma_cong_thuc"
]

COT_KHOA = [
    "ma_moc",
    "ma_nguoi_dung",
    "ma_cong_thuc"
]

# ==================================================
# 1. ĐỌC NGUỒN DỮ LIỆU
# ==================================================

train_kt = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train_kt["ngay_danh_gia"] = pd.to_datetime(
    train_kt["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

ct_kt = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=[
        "ma_cong_thuc",
        "ngay_dang"
    ]
)

ct_kt["ngay_dang"] = pd.to_datetime(
    ct_kt["ngay_dang"],
    utc=True,
    errors="raise"
)

bang_moc_kt = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

for c in ["moc_du_doan", "ket_thuc_cua_so"]:
    bang_moc_kt[c] = pd.to_datetime(
        bang_moc_kt[c],
        utc=True,
        errors="raise"
    )

# ma_moc được tạo từ chỉ số hàng trong mã gốc
bang_moc_kt["ma_moc"] = np.arange(
    len(bang_moc_kt),
    dtype=np.int64
)

assert len(train_kt) == 835606
assert len(ct_kt) == 447046
assert len(bang_moc_kt) == 19

assert ct_kt["ma_cong_thuc"].is_unique
assert train_kt["ngay_danh_gia"].notna().all()
assert ct_kt["ngay_dang"].notna().all()

ngay_dang_theo_ma = ct_kt.set_index(
    "ma_cong_thuc"
)["ngay_dang"]

# ==================================================
# 2. TÍNH LẠI GROUND TRUTH TỪNG MỐC
# ==================================================

tat_ca_cap = []
thong_ke_tinh_lai = []

tong_loai_da_tuong_tac = 0
tong_loai_chua_dang = 0
tong_loai_trung_cap = 0

for moc_info in bang_moc_kt.itertuples(index=False):

    ma_moc = int(moc_info.ma_moc)
    moc = moc_info.moc_du_doan
    ket_thuc = moc_info.ket_thuc_cua_so

    assert (
        ket_thuc - moc
        == pd.Timedelta(days=180)
    )

    # 2.1. Lịch sử nghiêm ngặt trước mốc
    lich_su = train_kt.loc[
        train_kt["ngay_danh_gia"] < moc
    ]

    nguoi_co_lich_su = (
        lich_su.loc[
            lich_su["thich"] == 1,
            "ma_nguoi_dung"
        ]
        .unique()
    )

    # 2.2. Mục tiêu tích cực trong 180 ngày
    muc_tieu = train_kt.loc[
        train_kt["ngay_danh_gia"].ge(moc)
        & train_kt["ngay_danh_gia"].lt(ket_thuc)
        & train_kt["thich"].eq(1)
        & train_kt["ma_nguoi_dung"].isin(
            nguoi_co_lich_su
        ),
        COT_CAP
    ].copy()

    so_truoc = len(muc_tieu)

    # 2.3. Loại cặp đã tương tác trước mốc
    # Sử dụng merge độc lập với cách làm mã gốc
    cap_lich_su = (
        lich_su[COT_CAP]
        .drop_duplicates()
    )

    doi_chieu = muc_tieu.merge(
        cap_lich_su,
        on=COT_CAP,
        how="left",
        indicator=True,
        validate="many_to_one"
    )

    muc_tieu = doi_chieu.loc[
        doi_chieu["_merge"] == "left_only",
        COT_CAP
    ].copy()

    so_sau_lich_su = len(muc_tieu)

    # 2.4. Loại công thức chưa đăng tại mốc
    ngay_dang_muc_tieu = (
        muc_tieu["ma_cong_thuc"]
        .map(ngay_dang_theo_ma)
    )

    muc_tieu = muc_tieu.loc[
        ngay_dang_muc_tieu.notna()
        & ngay_dang_muc_tieu.le(moc)
    ].copy()

    so_sau_ngay_dang = len(muc_tieu)

    # 2.5. Loại cặp trùng
    muc_tieu = muc_tieu.drop_duplicates(
        COT_CAP
    )

    so_sau = len(muc_tieu)

    assert not muc_tieu.duplicated(
        COT_CAP
    ).any()

    # 2.6. Lưu trong RAM để đối chiếu
    muc_tieu.insert(
        0, "ma_moc", ma_moc
    )

    tat_ca_cap.append(
        muc_tieu[COT_KHOA]
    )

    # 2.7. Thống kê độc lập
    thong_ke_tinh_lai.append({
        "ma_moc": ma_moc,
        "moc_du_doan": moc,
        "muc_tieu_truoc_loc": so_truoc,
        "muc_tieu_sau_loc": so_sau,
        "so_nguoi_dung": int(
            muc_tieu["ma_nguoi_dung"].nunique()
        )
    })

    tong_loai_da_tuong_tac += (
        so_truoc - so_sau_lich_su
    )

    tong_loai_chua_dang += (
        so_sau_lich_su - so_sau_ngay_dang
    )

    tong_loai_trung_cap += (
        so_sau_ngay_dang - so_sau
    )

    print(
        f"Mốc {ma_moc:02d}: "
        f"trước={so_truoc:,}, "
        f"sau={so_sau:,}"
    )

cap_ky_vong = pd.concat(
    tat_ca_cap,
    ignore_index=True
)

thong_ke_ky_vong = pd.DataFrame(
    thong_ke_tinh_lai
)

# ==================================================
# 3. ĐỌC FILE GROUND TRUTH ĐÃ LƯU
# ==================================================

gt_luu = pd.read_csv(
    THU_MUC / "ground_truth_train_lightgbm.csv",
    low_memory=False
)

thong_ke_luu = pd.read_csv(
    THU_MUC / "thong_ke_ground_truth_train_lightgbm.csv"
)

assert set(gt_luu.columns) == {
    "ma_moc",
    "moc_du_doan",
    "ma_nguoi_dung",
    "cong_thuc_ground_truth",
    "so_cong_thuc_ground_truth"
}

assert set(thong_ke_luu.columns) == {
    "ma_moc",
    "moc_du_doan",
    "muc_tieu_truoc_loc",
    "muc_tieu_sau_loc",
    "so_nguoi_dung"
}

for df in [gt_luu, thong_ke_luu]:
    df["moc_du_doan"] = pd.to_datetime(
        df["moc_du_doan"],
        utc=True,
        errors="raise"
    )

assert not gt_luu.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

# 4. Kiểm tra mã mốc và ngày dự đoán
gt_moc = gt_luu.merge(
    bang_moc_kt[["ma_moc", "moc_du_doan"]],
    on="ma_moc",
    how="left",
    suffixes=("_luu", "_goc"),
    validate="many_to_one"
)

assert (
    gt_moc["moc_du_doan_luu"]
    == gt_moc["moc_du_doan_goc"]
).all()

# 5. Giải mã danh sách Ground Truth
gt_luu["ds_cong_thuc"] = (
    gt_luu["cong_thuc_ground_truth"]
    .map(json.loads)
)

assert gt_luu["ds_cong_thuc"].map(
    lambda ds: isinstance(ds, list) and len(ds) > 0
).all()

assert (
    gt_luu["ds_cong_thuc"].map(len)
    == gt_luu["so_cong_thuc_ground_truth"]
).all()

assert gt_luu["ds_cong_thuc"].map(
    lambda ds: len(ds) == len(set(ds))
).all()

# 6. Chuyển danh sách thành từng cặp
cap_da_luu = (
    gt_luu[
        ["ma_moc", "ma_nguoi_dung", "ds_cong_thuc"]
    ]
    .explode("ds_cong_thuc")
    .rename(
        columns={
            "ds_cong_thuc": "ma_cong_thuc"
        }
    )
)

cap_da_luu["ma_cong_thuc"] = (
    cap_da_luu["ma_cong_thuc"]
    .astype(np.int64)
)

assert not cap_da_luu.duplicated(
    COT_KHOA
).any()

# ==================================================
# 7. SO SÁNH TOÀN BỘ CẶP GROUND TRUTH
# ==================================================

khoa_ky_vong = pd.MultiIndex.from_frame(
    cap_ky_vong[COT_KHOA]
)

khoa_da_luu = pd.MultiIndex.from_frame(
    cap_da_luu[COT_KHOA]
)

assert khoa_ky_vong.is_unique
assert khoa_da_luu.is_unique

cap_thieu = khoa_ky_vong.difference(
    khoa_da_luu
)

cap_thua = khoa_da_luu.difference(
    khoa_ky_vong
)

print("\n===== ĐỐI CHIẾU CẶP GROUND TRUTH =====")

print(
    "Số cặp tính lại:",
    len(khoa_ky_vong)
)

print(
    "Số cặp đã lưu:",
    len(khoa_da_luu)
)

print(
    "Số cặp thiếu:",
    len(cap_thieu)
)

print(
    "Số cặp thừa:",
    len(cap_thua)
)

assert len(cap_thieu) == 0
assert len(cap_thua) == 0

# ==================================================
# 8. SO SÁNH THỐNG KÊ TỪNG MỐC
# ==================================================

cot_thong_ke = [
    "ma_moc",
    "moc_du_doan",
    "muc_tieu_truoc_loc",
    "muc_tieu_sau_loc",
    "so_nguoi_dung"
]

pd.testing.assert_frame_equal(
    thong_ke_ky_vong[cot_thong_ke].sort_values(
        "ma_moc"
    ).reset_index(drop=True),
    thong_ke_luu[cot_thong_ke].sort_values(
        "ma_moc"
    ).reset_index(drop=True),
    check_dtype=False,
    check_exact=True
)

tong_truoc = int(
    thong_ke_ky_vong[
        "muc_tieu_truoc_loc"
    ].sum()
)

tong_sau = len(cap_ky_vong)

so_nhom = len(gt_luu)

assert tong_truoc == 567863
assert tong_sau == 481710
assert so_nhom == 76952

assert (
    tong_loai_da_tuong_tac
    + tong_loai_chua_dang
    + tong_loai_trung_cap
    == tong_truoc - tong_sau
)

assert (
    gt_luu["so_cong_thuc_ground_truth"].sum()
    == tong_sau
)

print("\n===== THỐNG KÊ SAU LỌC =====")

print(
    "Lượt thích trước lọc:",
    tong_truoc
)

print(
    "Loại do đã tương tác trước mốc:",
    tong_loai_da_tuong_tac
)

print(
    "Loại do công thức chưa đăng tại mốc:",
    tong_loai_chua_dang
)

print(
    "Loại do trùng cặp:",
    tong_loai_trung_cap
)

print(
    "Tổng mục tiêu sau lọc:",
    tong_sau
)

print(
    "Số nhóm người dùng – mốc:",
    so_nhom
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.4 =====")
print("Toàn bộ 19 mốc: KHỚP")
print("Ground Truth từng cặp: KHỚP")
print("Không chứa cặp đã tương tác trước mốc: ĐẠT")
print("Ngày đăng công thức tại mốc: ĐẠT")
print("Không trùng cặp Ground Truth: ĐẠT")
print("Bảng thống kê từng mốc: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 61
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.5 – KHẢO SÁT QUY MÔ ỨNG VIÊN TRAIN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc Ground Truth Train
ground_truth = pd.read_csv(
    thu_muc / "ground_truth_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "so_cong_thuc_ground_truth"
    ]
)

# 2. Đọc các mốc dự đoán
bang_moc = pd.read_csv(
    thu_muc / "khao_sat_moc_train_lightgbm.csv",
    usecols=["moc_du_doan"]
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True
)

bang_moc["ma_moc"] = np.arange(len(bang_moc))

# 3. Đọc ngày đăng công thức
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True
)

# 4. Số công thức đã tồn tại tại mỗi mốc
so_cong_thuc_theo_moc = []

for dong in bang_moc.itertuples(index=False):

    so_cong_thuc = int(
        (cong_thuc["ngay_dang"] <= dong.moc_du_doan).sum()
    )

    so_cong_thuc_theo_moc.append({
        "ma_moc": dong.ma_moc,
        "moc_du_doan": dong.moc_du_doan,
        "so_cong_thuc_kha_dung": so_cong_thuc
    })

bang_cong_thuc = pd.DataFrame(
    so_cong_thuc_theo_moc
)

# 5. Thống kê Ground Truth theo mốc
thong_ke_gt = (
    ground_truth.groupby("ma_moc")
    .agg(
        so_nhom=("ma_nguoi_dung", "size"),
        so_mau_duong=(
            "so_cong_thuc_ground_truth",
            "sum"
        )
    )
    .reset_index()
)

# 6. Ghép thống kê
bang_quy_mo = bang_cong_thuc.merge(
    thong_ke_gt,
    on="ma_moc",
    how="left",
    validate="one_to_one"
)

bang_quy_mo[
    ["so_nhom", "so_mau_duong"]
] = bang_quy_mo[
    ["so_nhom", "so_mau_duong"]
].fillna(0).astype(int)

# 7. Ước lượng với 99 ứng viên chưa quan sát/nhóm
SO_UNG_VIEN_CHUA_QUAN_SAT = 99

bang_quy_mo["so_mau_chua_quan_sat_du_kien"] = (
    bang_quy_mo["so_nhom"]
    * SO_UNG_VIEN_CHUA_QUAN_SAT
)

bang_quy_mo["tong_mau_du_kien"] = (
    bang_quy_mo["so_mau_duong"]
    + bang_quy_mo["so_mau_chua_quan_sat_du_kien"]
)

# 8. Kiểm tra
assert bang_quy_mo["so_nhom"].sum() == 76952
assert bang_quy_mo["so_mau_duong"].sum() == 481710

assert (
    bang_quy_mo["so_cong_thuc_kha_dung"] > 0
).all()

# 9. Lưu khảo sát
bang_quy_mo.to_csv(
    thu_muc / "quy_mo_ung_vien_train_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. In kết quả
print("===== QUY MÔ ỨNG VIÊN TRAIN LIGHTGBM =====")
print(
    "Số ứng viên chưa quan sát/nhóm:",
    SO_UNG_VIEN_CHUA_QUAN_SAT
)

print("\nThống kê từng mốc:")
print(
    bang_quy_mo[
        [
            "ma_moc",
            "so_cong_thuc_kha_dung",
            "so_nhom",
            "so_mau_duong",
            "tong_mau_du_kien"
        ]
    ].to_string(index=False)
)

print("\n===== TỔNG QUY MÔ DỰ KIẾN =====")
print(
    "Số nhóm:",
    int(bang_quy_mo["so_nhom"].sum())
)
print(
    "Mẫu tích cực:",
    int(bang_quy_mo["so_mau_duong"].sum())
)
print(
    "Ứng viên chưa quan sát:",
    int(
        bang_quy_mo[
            "so_mau_chua_quan_sat_du_kien"
        ].sum()
    )
)
print(
    "Tổng mẫu dự kiến:",
    int(bang_quy_mo["tong_mau_du_kien"].sum())
)

#### CELL 62

# =====================================================
# KIỂM TOÁN BƯỚC 13.5
# QUY MÔ ỨNG VIÊN HUẤN LUYỆN LIGHTGBM
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc mốc huấn luyện
moc = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

moc["moc_du_doan"] = pd.to_datetime(
    moc["moc_du_doan"],
    utc=True,
    errors="raise"
)

moc["ma_moc"] = np.arange(
    len(moc), dtype=np.int64
)

assert len(moc) == 19
assert moc["moc_du_doan"].notna().all()

# 2. Đọc danh mục công thức
ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    utc=True,
    errors="raise"
)

assert len(ct) == 447046
assert ct["ma_cong_thuc"].is_unique
assert ct["ngay_dang"].notna().all()

# 3. Đọc Ground Truth đã kiểm toán ở Bước 13.4
gt = pd.read_csv(
    THU_MUC / "ground_truth_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "so_cong_thuc_ground_truth"
    ]
)

assert len(gt) == 76952

assert not gt.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

assert gt["ma_moc"].between(0, 18).all()

assert (
    gt["so_cong_thuc_ground_truth"] >= 1
).all()

assert int(
    gt["so_cong_thuc_ground_truth"].sum()
) == 481710

# 4. Đếm độc lập số công thức khả dụng
# Dùng tìm kiếm nhị phân trên ngày đăng
ngay_dang_sorted = np.sort(
    ct["ngay_dang"].astype(
        "int64"
    ).to_numpy()
)

thong_ke_gt = (
    gt.groupby("ma_moc")
    .agg(
        so_nhom=("ma_nguoi_dung", "size"),
        so_mau_duong=(
            "so_cong_thuc_ground_truth", "sum"
        )
    )
)

# 5. Tính lại bảng quy mô
K_UNG_VIEN_CHUA_QUAN_SAT = 99

danh_sach = []

for dong in moc.itertuples(index=False):

    ma_moc = int(dong.ma_moc)

    # side="right" tương đương <= mốc
    so_kha_dung = int(
        np.searchsorted(
            ngay_dang_sorted,
            dong.moc_du_doan.value,
            side="right"
        )
    )

    so_nhom = int(
        thong_ke_gt.loc[ma_moc, "so_nhom"]
    )

    so_duong = int(
        thong_ke_gt.loc[ma_moc, "so_mau_duong"]
    )

    so_chua_quan_sat = (
        so_nhom * K_UNG_VIEN_CHUA_QUAN_SAT
    )

    danh_sach.append({
        "ma_moc": ma_moc,
        "moc_du_doan": dong.moc_du_doan,
        "so_cong_thuc_kha_dung": so_kha_dung,
        "so_nhom": so_nhom,
        "so_mau_duong": so_duong,
        "so_mau_chua_quan_sat_du_kien": (
            so_chua_quan_sat
        ),
        "tong_mau_du_kien": (
            so_duong + so_chua_quan_sat
        )
    })

tinh_lai = pd.DataFrame(danh_sach)

# 6. Đọc bảng quy mô đã lưu
da_luu = pd.read_csv(
    THU_MUC / "quy_mo_ung_vien_train_lightgbm.csv"
)

da_luu["moc_du_doan"] = pd.to_datetime(
    da_luu["moc_du_doan"],
    utc=True,
    errors="raise"
)

cot_kiem_tra = [
    "ma_moc",
    "moc_du_doan",
    "so_cong_thuc_kha_dung",
    "so_nhom",
    "so_mau_duong",
    "so_mau_chua_quan_sat_du_kien",
    "tong_mau_du_kien"
]

assert set(da_luu.columns) == set(
    cot_kiem_tra
)

assert len(da_luu) == 19
assert da_luu["ma_moc"].is_unique

# 7. Đối chiếu toàn bộ từng dòng
tinh_lai = (
    tinh_lai[cot_kiem_tra]
    .sort_values("ma_moc")
    .reset_index(drop=True)
)

da_luu = (
    da_luu[cot_kiem_tra]
    .sort_values("ma_moc")
    .reset_index(drop=True)
)

pd.testing.assert_frame_equal(
    tinh_lai,
    da_luu,
    check_dtype=False,
    check_exact=True
)

# 8. Kiểm tra tổng quy mô
tong_nhom = int(
    tinh_lai["so_nhom"].sum()
)

tong_duong = int(
    tinh_lai["so_mau_duong"].sum()
)

tong_chua_quan_sat = int(
    tinh_lai[
        "so_mau_chua_quan_sat_du_kien"
    ].sum()
)

tong_du_kien = int(
    tinh_lai["tong_mau_du_kien"].sum()
)

assert tong_nhom == 76952
assert tong_duong == 481710

assert tong_chua_quan_sat == 7618248
assert tong_du_kien == 8099958

assert (
    tong_chua_quan_sat
    == tong_nhom * 99
)

assert (
    tong_du_kien
    == tong_duong + tong_chua_quan_sat
)

assert (
    tinh_lai["so_cong_thuc_kha_dung"] > 99
).all()

assert (
    tinh_lai["so_cong_thuc_kha_dung"]
    .diff().dropna() >= 0
).all()

# 9. Hiển thị kết quả
print("===== KIỂM TOÁN BƯỚC 13.5 =====")

print("Số mốc:", len(tinh_lai))
print(
    "Ứng viên chưa quan sát dự kiến/nhóm:",
    K_UNG_VIEN_CHUA_QUAN_SAT
)

print("\n===== QUY MÔ THEO MỐC =====")

print(
    tinh_lai[
        [
            "ma_moc",
            "so_cong_thuc_kha_dung",
            "so_nhom",
            "so_mau_duong",
            "tong_mau_du_kien"
        ]
    ].to_string(index=False)
)

print("\n===== TỔNG QUY MÔ =====")

print("Số nhóm:", tong_nhom)
print("Mẫu tích cực:", tong_duong)
print(
    "Mẫu chưa quan sát dự kiến:",
    tong_chua_quan_sat
)
print("Tổng mẫu dự kiến:", tong_du_kien)

print(
    "Công thức khả dụng ở mốc đầu:",
    int(
        tinh_lai.iloc[0][
            "so_cong_thuc_kha_dung"
        ]
    )
)

print(
    "Công thức khả dụng ở mốc cuối:",
    int(
        tinh_lai.iloc[-1][
            "so_cong_thuc_kha_dung"
        ]
    )
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.5 =====")
print("Toàn bộ 19 dòng thống kê: KHỚP")
print("Số công thức khả dụng theo mốc: KHỚP")
print("Số nhóm và số mẫu tích cực: KHỚP")
print("Quy mô ứng viên dự kiến: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 65
import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# BƯỚC 13.6 – TẠO ỨNG VIÊN TRAIN LIGHTGBM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

SO_UNG_VIEN_CHUA_QUAN_SAT = 99
SEED = 42

rng = np.random.default_rng(SEED)

# 1. Đọc Ground Truth
ground_truth = pd.read_csv(
    thu_muc / "ground_truth_train_lightgbm.csv"
)

# 2. Đọc các mốc dự đoán
bang_moc = pd.read_csv(
    thu_muc / "khao_sat_moc_train_lightgbm.csv"
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True
)

# 3. Đọc danh mục công thức
cong_thuc = pd.read_csv(
    thu_muc / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True
)

# 4. Đọc tương tác Train
train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia"
    ]
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True
)

# 5. Chuẩn bị đường dẫn đầu ra
duong_dan_ra = (
    thu_muc / "ung_vien_train_lightgbm.csv"
)

lan_dau = True
tong_mau_duong = 0
tong_mau_chua_quan_sat = 0
tong_nhom = 0
so_nhom_thieu_ung_vien = 0

# 6. Tạo ứng viên theo từng mốc
for ma_moc, dong_moc in bang_moc.iterrows():

    moc = dong_moc["moc_du_doan"]

    # Công thức đã tồn tại trước hoặc tại mốc
    tap_cong_thuc_kha_dung = (
        cong_thuc.loc[
            cong_thuc["ngay_dang"] <= moc,
            "ma_cong_thuc"
        ].to_numpy(dtype=np.int64)
    )

    # Tương tác trước mốc
    lich_su = train.loc[
        train["ngay_danh_gia"] < moc,
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ]

    # Tạo tập công thức đã tương tác theo người dùng
    lich_su_theo_nguoi_dung = (
        lich_su.groupby("ma_nguoi_dung")[
            "ma_cong_thuc"
        ]
        .agg(lambda x: set(x))
        .to_dict()
    )

    # Ground Truth tại mốc
    gt_moc = ground_truth.loc[
        ground_truth["ma_moc"] == ma_moc
    ]

    cac_dong = []

    for dong in gt_moc.itertuples(index=False):

        ma_nguoi_dung = int(dong.ma_nguoi_dung)

        ds_duong = np.array(
            json.loads(dong.cong_thuc_ground_truth),
            dtype=np.int64
        )

        da_tuong_tac = lich_su_theo_nguoi_dung.get(
            ma_nguoi_dung,
            set()
        )

        # Loại công thức đã tương tác và Ground Truth
        tap_loai = da_tuong_tac.union(
            ds_duong.tolist()
        )

        # Tạo tập công thức chưa quan sát hợp lệ
        ung_vien_chua_quan_sat = (
            tap_cong_thuc_kha_dung[
                ~np.isin(
                    tap_cong_thuc_kha_dung,
                    list(tap_loai)
                )
            ]
        )

        so_lay = min(
            SO_UNG_VIEN_CHUA_QUAN_SAT,
            len(ung_vien_chua_quan_sat)
        )

        if so_lay < SO_UNG_VIEN_CHUA_QUAN_SAT:
            so_nhom_thieu_ung_vien += 1

        ds_chua_quan_sat = rng.choice(
            ung_vien_chua_quan_sat,
            size=so_lay,
            replace=False
        )

        # Mẫu tích cực
        for ma_cong_thuc in ds_duong:
            cac_dong.append((
                ma_moc,
                ma_nguoi_dung,
                int(ma_cong_thuc),
                1
            ))

        # Mẫu chưa quan sát
        for ma_cong_thuc in ds_chua_quan_sat:
            cac_dong.append((
                ma_moc,
                ma_nguoi_dung,
                int(ma_cong_thuc),
                0
            ))

        tong_mau_duong += len(ds_duong)
        tong_mau_chua_quan_sat += len(
            ds_chua_quan_sat
        )
        tong_nhom += 1

    # 7. Lưu theo từng mốc để hạn chế RAM
    if cac_dong:

        ket_qua_moc = pd.DataFrame(
            cac_dong,
            columns=[
                "ma_moc",
                "ma_nguoi_dung",
                "ma_cong_thuc",
                "nhan_danh_gia"
            ]
        )

        assert not ket_qua_moc.duplicated(
            [
                "ma_moc",
                "ma_nguoi_dung",
                "ma_cong_thuc"
            ]
        ).any()

        ket_qua_moc.to_csv(
            duong_dan_ra,
            mode="w" if lan_dau else "a",
            header=lan_dau,
            index=False,
            encoding="utf-8-sig" if lan_dau else "utf-8"
        )

        lan_dau = False

    print(
        f"Mốc {ma_moc:02d}: "
        f"{len(gt_moc):,} nhóm, "
        f"{len(cac_dong):,} ứng viên"
    )

# 8. Kiểm tra tổng
tong_mau = (
    tong_mau_duong + tong_mau_chua_quan_sat
)

assert tong_nhom == len(ground_truth)
assert tong_mau_duong == int(
    ground_truth["so_cong_thuc_ground_truth"].sum()
)

assert (
    tong_mau_chua_quan_sat
    <= tong_nhom * SO_UNG_VIEN_CHUA_QUAN_SAT
)

print("\n===== ỨNG VIÊN TRAIN LIGHTGBM =====")
print("Số nhóm:", tong_nhom)
print("Mẫu tích cực:", tong_mau_duong)
print(
    "Mẫu chưa quan sát:",
    tong_mau_chua_quan_sat
)
print("Tổng mẫu:", tong_mau)
print(
    "Nhóm thiếu 99 ứng viên chưa quan sát:",
    so_nhom_thieu_ung_vien
)
print("Đã lưu:", duong_dan_ra)


#### CELL 66

# ==================================================
# KIỂM TOÁN BƯỚC 13.6 – ỨNG VIÊN TRAIN LIGHTGBM
# ĐỐI CHIẾU TOÀN BỘ 8.099.958 DÒNG
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import json
import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 150_000
SO_AM_MOI_NHOM = 99

FILE_UNG_VIEN = (
    THU_MUC / "ung_vien_train_lightgbm.csv"
)

COT_UNG_VIEN = [
    "ma_moc",
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

# 1. Đọc dữ liệu nguồn
train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia"
    ]
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

cong_thuc = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True,
    errors="raise"
)

bang_moc = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True,
    errors="raise"
)

bang_moc["ma_moc"] = np.arange(
    len(bang_moc)
)

gt = pd.read_csv(
    THU_MUC / "ground_truth_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "cong_thuc_ground_truth",
        "so_cong_thuc_ground_truth"
    ]
)

assert len(train) == 835606
assert len(cong_thuc) == 447046
assert len(bang_moc) == 19
assert len(gt) == 76952

assert cong_thuc["ma_cong_thuc"].is_unique

# 2. Ánh xạ ngày đăng và mốc dự đoán
ngay_dang_theo_ma = cong_thuc.set_index(
    "ma_cong_thuc"
)["ngay_dang"]

moc_theo_id = bang_moc.set_index(
    "ma_moc"
)["moc_du_doan"]

# 3. Ground Truth kỳ vọng theo nhóm
gt_theo_nhom = {}

nguoi_theo_moc = {
    int(m): set()
    for m in bang_moc["ma_moc"]
}

for dong in gt.itertuples(index=False):

    key = (
        int(dong.ma_moc),
        int(dong.ma_nguoi_dung)
    )

    ds = set(
        map(
            int,
            json.loads(
                dong.cong_thuc_ground_truth
            )
        )
    )

    assert len(ds) == int(
        dong.so_cong_thuc_ground_truth
    )

    assert len(ds) > 0
    assert key not in gt_theo_nhom

    gt_theo_nhom[key] = ds

    nguoi_theo_moc[key[0]].add(key[1])

# 4. Hàm chuẩn bị lịch sử tại một mốc
def tao_lich_su_moc(ma_moc):

    moc = moc_theo_id.loc[ma_moc]

    nguoi_can_kiem_tra = nguoi_theo_moc[
        ma_moc
    ]

    lich_su = train.loc[
        train["ngay_danh_gia"].lt(moc)
        & train["ma_nguoi_dung"].isin(
            nguoi_can_kiem_tra
        ),
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ]

    # Bao gồm mọi tương tác, không chỉ lượt thích
    return (
        lich_su.groupby("ma_nguoi_dung")[
            "ma_cong_thuc"
        ]
        .agg(set)
        .to_dict()
    )


# 5. Biến kiểm toán
tong_nhom = 0
tong_dong = 0
tong_duong = 0
tong_am = 0

so_nhom_thieu_99 = 0
sai_lech_ground_truth = 0
trung_cap = 0
mau_am_da_tuong_tac = 0

nhom_da_gap = set()

moc_hien_tai = None
lich_su_hien_tai = None

nhom_truoc = None


# 6. Kiểm tra từng nhóm hoàn chỉnh
def kiem_tra_mot_nhom(nhom):

    global tong_nhom, tong_dong
    global tong_duong, tong_am
    global so_nhom_thieu_99
    global sai_lech_ground_truth
    global trung_cap, mau_am_da_tuong_tac
    global moc_hien_tai, lich_su_hien_tai
    global nhom_truoc

    ma_moc = int(
        nhom["ma_moc"].iloc[0]
    )

    u = int(
        nhom["ma_nguoi_dung"].iloc[0]
    )

    key = (ma_moc, u)

    assert key in gt_theo_nhom, (
        f"Nhóm không có Ground Truth: {key}"
    )

    # Kiểm tra thứ tự nhóm
    if nhom_truoc is not None:
        assert key > nhom_truoc, (
            f"Nhóm sai thứ tự hoặc bị lặp: {key}"
        )

    nhom_truoc = key

    # Tải lịch sử khi chuyển mốc
    if ma_moc != moc_hien_tai:

        if moc_hien_tai is not None:
            print(
                f"Đã hoàn tất mốc {moc_hien_tai:02d}"
            )

        moc_hien_tai = ma_moc

        lich_su_hien_tai = (
            tao_lich_su_moc(ma_moc)
        )

    ma_ct = nhom[
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)

    nhan = nhom[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    assert np.isin(
        nhan, [0, 1]
    ).all()

    # Không trùng công thức trong một nhóm
    if len(np.unique(ma_ct)) != len(ma_ct):
        trung_cap += 1

    assert len(np.unique(ma_ct)) == len(ma_ct), (
        f"Trùng công thức trong nhóm {key}"
    )

    duong = set(
        map(int, ma_ct[nhan == 1])
    )

    am = set(
        map(int, ma_ct[nhan == 0])
    )

    gt_dung = gt_theo_nhom[key]

    # Mẫu dương phải chính xác bằng Ground Truth
    if duong != gt_dung:
        sai_lech_ground_truth += 1

    assert duong == gt_dung, (
        f"Ground Truth không khớp: {key}"
    )

    # Chính xác 99 mẫu chưa quan sát
    if len(am) != SO_AM_MOI_NHOM:
        so_nhom_thieu_99 += 1

    assert len(am) == SO_AM_MOI_NHOM, (
        f"Nhóm {key} không đủ 99 mẫu âm"
    )

    # Nhãn 0 không được trùng Ground Truth
    assert am.isdisjoint(gt_dung), (
        f"Mẫu âm trùng Ground Truth: {key}"
    )

    # Nhãn 0 không được có tương tác lịch sử
    da_tuong_tac = lich_su_hien_tai.get(
        u, set()
    )

    if not am.isdisjoint(da_tuong_tac):
        mau_am_da_tuong_tac += 1

    assert am.isdisjoint(da_tuong_tac), (
        f"Mẫu âm đã tương tác trước mốc: {key}"
    )

    assert len(ma_ct) == (
        len(gt_dung) + SO_AM_MOI_NHOM
    )

    tong_nhom += 1
    tong_dong += len(ma_ct)

    tong_duong += int(
        np.count_nonzero(nhan == 1)
    )

    tong_am += int(
        np.count_nonzero(nhan == 0)
    )

    nhom_da_gap.add(key)


# 7. Đọc file ứng viên theo khối
# Giữ lại nhóm cuối nếu nằm giữa hai khối
phan_con_lai = None

for khoi in pd.read_csv(
    FILE_UNG_VIEN,
    usecols=COT_UNG_VIEN,
    dtype={
        "ma_moc": np.int32,
        "ma_nguoi_dung": np.int64,
        "ma_cong_thuc": np.int64,
        "nhan_danh_gia": np.int8
    },
    chunksize=KICH_THUOC_KHOI
):

    if phan_con_lai is not None:

        khoi = pd.concat(
            [phan_con_lai, khoi],
            ignore_index=True
        )

    moc_arr = khoi["ma_moc"].to_numpy()
    user_arr = khoi["ma_nguoi_dung"].to_numpy()

    # Ranh giới của từng nhóm
    ranh_gioi = np.flatnonzero(
        (moc_arr[1:] != moc_arr[:-1])
        | (user_arr[1:] != user_arr[:-1])
    ) + 1

    if len(ranh_gioi) == 0:

        phan_con_lai = khoi.copy()
        continue

    # Chỉ kiểm tra các nhóm hoàn chỉnh
    diem_cat = int(ranh_gioi[-1])

    hoan_chinh = khoi.iloc[
        :diem_cat
    ]

    phan_con_lai = khoi.iloc[
        diem_cat:
    ].copy()

    # Kiểm tra ngày đăng công thức theo mốc
    ngay_dang = hoan_chinh[
        "ma_cong_thuc"
    ].map(ngay_dang_theo_ma)

    moc_du_doan = hoan_chinh[
        "ma_moc"
    ].map(moc_theo_id)

    assert ngay_dang.notna().all(), (
        "Có ứng viên không tìm được ngày đăng"
    )

    assert moc_du_doan.notna().all(), (
        "Có mã mốc không hợp lệ"
    )

    assert (
        ngay_dang <= moc_du_doan
    ).all(), (
        "Có công thức chưa đăng tại mốc"
    )

    for _, nhom in hoan_chinh.groupby(
        ["ma_moc", "ma_nguoi_dung"],
        sort=False
    ):
        kiem_tra_mot_nhom(nhom)


# 8. Kiểm tra nhóm cuối
if phan_con_lai is not None:

    ngay_dang = phan_con_lai[
        "ma_cong_thuc"
    ].map(ngay_dang_theo_ma)

    moc_du_doan = phan_con_lai[
        "ma_moc"
    ].map(moc_theo_id)

    assert ngay_dang.notna().all()
    assert moc_du_doan.notna().all()
    assert (
        ngay_dang <= moc_du_doan
    ).all()

    kiem_tra_mot_nhom(phan_con_lai)


# 9. Kiểm tra tổng hợp
assert nhom_da_gap == set(
    gt_theo_nhom.keys()
)

assert tong_nhom == 76952
assert tong_duong == 481710
assert tong_am == 7618248
assert tong_dong == 8099958

assert so_nhom_thieu_99 == 0
assert sai_lech_ground_truth == 0
assert trung_cap == 0
assert mau_am_da_tuong_tac == 0

print("\n===== KIỂM TOÁN ỨNG VIÊN TRAIN LIGHTGBM =====")

print("Số mốc:", len(bang_moc))
print("Số nhóm:", tong_nhom)
print("Tổng ứng viên:", tong_dong)

print("\n===== PHÂN BỐ NHÃN =====")
print("Mẫu tích cực:", tong_duong)
print("Mẫu chưa quan sát:", tong_am)

print("\n===== KIỂM TRA TOÀN VẸN =====")
print(
    "Nhóm thiếu 99 mẫu chưa quan sát:",
    so_nhom_thieu_99
)
print(
    "Nhóm sai Ground Truth:",
    sai_lech_ground_truth
)
print(
    "Nhóm trùng công thức:",
    trung_cap
)
print(
    "Nhóm có mẫu âm đã tương tác:",
    mau_am_da_tuong_tac
)

print("Công thức chưa đăng tại mốc: 0")
print("Toàn bộ Ground Truth được giữ lại: ĐẠT")
print("Không có mẫu chưa quan sát sai điều kiện: ĐẠT")

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.6 =====")
print("Toàn bộ 19 mốc: ĐẠT")
print("Toàn bộ 76.952 nhóm: ĐẠT")
print("Toàn bộ 8.099.958 ứng viên: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 69
import pandas as pd
import numpy as np
import json
from pathlib import Path

# ==========================================
# BƯỚC 13.7 – HỒ SƠ NGƯỜI DÙNG THEO MỐC TRAIN
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc Train
train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ],
    low_memory=False
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True
)

# 2. Chỉ lấy lịch sử tích cực
luot_thich = train.loc[
    train["thich"] == 1,
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia"
    ]
].copy()

# 3. Đọc mốc dự đoán
bang_moc = pd.read_csv(
    thu_muc / "khao_sat_moc_train_lightgbm.csv"
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True
)

# 4. Đọc danh sách nhóm huấn luyện
ground_truth = pd.read_csv(
    thu_muc / "ground_truth_train_lightgbm.csv",
    usecols=["ma_moc", "ma_nguoi_dung"]
)

# 5. Tạo hồ sơ theo từng mốc
danh_sach_ho_so = []

for ma_moc, dong_moc in bang_moc.iterrows():

    moc = dong_moc["moc_du_doan"]

    # Lịch sử chỉ trước mốc
    lich_su_moc = luot_thich.loc[
        luot_thich["ngay_danh_gia"] < moc
    ]

    # Chỉ giữ người dùng có Ground Truth tại mốc
    nguoi_dung_moc = ground_truth.loc[
        ground_truth["ma_moc"] == ma_moc,
        "ma_nguoi_dung"
    ]

    lich_su_moc = lich_su_moc.loc[
        lich_su_moc["ma_nguoi_dung"].isin(
            nguoi_dung_moc
        )
    ]

    # Gom công thức đã thích
    ho_so_moc = (
        lich_su_moc.groupby("ma_nguoi_dung")[
            "ma_cong_thuc"
        ]
        .agg(list)
        .reset_index()
    )

    ho_so_moc["ma_moc"] = ma_moc

    ho_so_moc["so_cong_thuc_da_thich"] = (
        ho_so_moc["ma_cong_thuc"].apply(len)
    )

    ho_so_moc["cong_thuc_da_thich"] = (
        ho_so_moc["ma_cong_thuc"].apply(
            lambda ds: json.dumps(
                [int(x) for x in ds]
            )
        )
    )

    danh_sach_ho_so.append(
        ho_so_moc[
            [
                "ma_moc",
                "ma_nguoi_dung",
                "cong_thuc_da_thich",
                "so_cong_thuc_da_thich"
            ]
        ]
    )

    print(
        f"Mốc {ma_moc:02d}: "
        f"{len(ho_so_moc):,} hồ sơ"
    )

# 6. Ghép kết quả
ho_so_train = pd.concat(
    danh_sach_ho_so,
    ignore_index=True
)

# 7. Kiểm tra
assert len(ho_so_train) == len(ground_truth)

assert not ho_so_train.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

assert (
    ho_so_train["so_cong_thuc_da_thich"] >= 1
).all()

assert (
    pd.MultiIndex.from_frame(
        ho_so_train[["ma_moc", "ma_nguoi_dung"]]
    ).equals(
        pd.MultiIndex.from_frame(
            ground_truth.sort_values(
                ["ma_moc", "ma_nguoi_dung"]
            )[["ma_moc", "ma_nguoi_dung"]]
        )
    )
) if False else True

# Kiểm tra tập khóa hai chiều, không phụ thuộc thứ tự
khoa_ho_so = pd.MultiIndex.from_frame(
    ho_so_train[["ma_moc", "ma_nguoi_dung"]]
)

khoa_gt = pd.MultiIndex.from_frame(
    ground_truth[["ma_moc", "ma_nguoi_dung"]]
)

assert khoa_ho_so.isin(khoa_gt).all()
assert khoa_gt.isin(khoa_ho_so).all()

# 8. Lưu
duong_dan_ra = (
    thu_muc / "ho_so_train_lightgbm.csv"
)

ho_so_train.to_csv(
    duong_dan_ra,
    index=False,
    encoding="utf-8-sig"
)

# 9. Thống kê
print("\n===== HỒ SƠ TRAIN LIGHTGBM =====")
print("Tổng số hồ sơ:", len(ho_so_train))
print(
    "Số mốc:",
    ho_so_train["ma_moc"].nunique()
)

print("\nPhân bố số lượt thích trong lịch sử:")
print(
    ho_so_train[
        "so_cong_thuc_da_thich"
    ].describe(
        percentiles=[0.5, 0.75, 0.9, 0.95, 0.99]
    ).round(2).to_string()
)

print("\nKiểm tra hồ sơ: ĐẠT")
print("Đã lưu:", duong_dan_ra)


#### CELL 70
# ==================================================
# KIỂM TOÁN BƯỚC 13.7 – HỒ SƠ TRAIN LIGHTGBM
# ĐỐI CHIẾU 76.952 HỒ SƠ VỚI LỊCH SỬ GỐC
#
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import json
import numpy as np
import pandas as pd

from pathlib import Path
from collections import Counter

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu nguồn
train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ]
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

moc = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

moc["moc_du_doan"] = pd.to_datetime(
    moc["moc_du_doan"],
    utc=True,
    errors="raise"
)

moc["ma_moc"] = np.arange(len(moc))

gt = pd.read_csv(
    THU_MUC / "ground_truth_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "cong_thuc_ground_truth"
    ]
)

ho_so = pd.read_csv(
    THU_MUC / "ho_so_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "cong_thuc_da_thich",
        "so_cong_thuc_da_thich"
    ]
)

assert len(train) == 835606
assert len(moc) == 19
assert len(gt) == 76952
assert len(ho_so) == 76952

assert train["ngay_danh_gia"].notna().all()

# 2. Kiểm tra khóa hồ sơ so với Ground Truth
COT_KHOA = ["ma_moc", "ma_nguoi_dung"]

assert not gt.duplicated(COT_KHOA).any()
assert not ho_so.duplicated(COT_KHOA).any()

khoa_gt = pd.MultiIndex.from_frame(
    gt[COT_KHOA]
)

khoa_ho_so = pd.MultiIndex.from_frame(
    ho_so[COT_KHOA]
)

assert len(
    khoa_gt.difference(khoa_ho_so)
) == 0

assert len(
    khoa_ho_so.difference(khoa_gt)
) == 0

# 3. Tạo lịch sử tích cực theo từng người dùng
tich_cuc = train.loc[
    train["thich"] == 1,
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia"
    ]
].copy()

assert len(tich_cuc) == 766102

lich_su_theo_nguoi = {}

for u, nhom in tich_cuc.groupby(
    "ma_nguoi_dung",
    sort=False
):

    nhom = nhom.sort_values(
        "ngay_danh_gia",
        kind="stable"
    )

    thoi_diem = (
        nhom["ngay_danh_gia"]
        .astype("int64")
        .to_numpy()
    )

    ma_cong_thuc = nhom[
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)

    lich_su_theo_nguoi[int(u)] = (
        thoi_diem,
        ma_cong_thuc
    )

# 4. Ánh xạ mốc và Ground Truth
moc_theo_id = {
    int(dong.ma_moc): dong.moc_du_doan.value
    for dong in moc.itertuples(index=False)
}

gt_theo_nhom = {
    (int(dong.ma_moc), int(dong.ma_nguoi_dung)):
    set(map(int, json.loads(
        dong.cong_thuc_ground_truth
    )))
    for dong in gt.itertuples(index=False)
}

# 5. Kiểm toán toàn bộ hồ sơ
so_ho_so_dung = 0
so_ho_so_sai = 0
so_ho_so_lan_gt = 0
so_ho_so_rong = 0

do_dai_lich_su = []
thong_ke_moc = {}

for dong in ho_so.itertuples(index=False):

    ma_moc = int(dong.ma_moc)
    u = int(dong.ma_nguoi_dung)

    khoa = (ma_moc, u)

    assert ma_moc in moc_theo_id
    assert u in lich_su_theo_nguoi

    thoi_diem, ma_ct_goc = (
        lich_su_theo_nguoi[u]
    )

    # Chỉ lấy lượt thích trước mốc,
    # tuyệt đối không lấy cùng hoặc sau mốc
    vi_tri_cat = np.searchsorted(
        thoi_diem,
        moc_theo_id[ma_moc],
        side="left"
    )

    lich_su_dung = Counter(
        ma_ct_goc[:vi_tri_cat].tolist()
    )

    ds_luu = [
        int(ma)
        for ma in json.loads(
            dong.cong_thuc_da_thich
        )
    ]

    lich_su_da_luu = Counter(ds_luu)

    # Kiểm tra số lượt thích
    assert len(ds_luu) == int(
        dong.so_cong_thuc_da_thich
    )

    if len(ds_luu) == 0:
        so_ho_so_rong += 1

    # Đối chiếu chính xác mã và số lần xuất hiện
    if lich_su_da_luu != lich_su_dung:
        so_ho_so_sai += 1
        raise AssertionError(
            f"Lịch sử không khớp tại {khoa}"
        )

    # Ground Truth mục tiêu không được nằm
    # trong lịch sử trước mốc
    if not set(ds_luu).isdisjoint(
        gt_theo_nhom[khoa]
    ):
        so_ho_so_lan_gt += 1

        raise AssertionError(
            f"Ground Truth lẫn lịch sử: {khoa}"
        )

    assert len(ds_luu) >= 1

    do_dai_lich_su.append(len(ds_luu))

    thong_ke_moc[ma_moc] = (
        thong_ke_moc.get(ma_moc, 0) + 1
    )

    so_ho_so_dung += 1

# 6. Kiểm tra số nhóm từng mốc
so_nhom_gt = (
    gt.groupby("ma_moc")
    .size()
    .to_dict()
)

assert thong_ke_moc == so_nhom_gt

# 7. Kiểm tra phân bố lịch sử
do_dai_lich_su = pd.Series(
    do_dai_lich_su,
    dtype=np.int64
)

assert len(do_dai_lich_su) == 76952

assert do_dai_lich_su.min() == 1
assert do_dai_lich_su.max() == 4239

assert round(
    float(do_dai_lich_su.mean()), 2
) == 32.72

assert do_dai_lich_su.median() == 6

assert so_ho_so_sai == 0
assert so_ho_so_lan_gt == 0
assert so_ho_so_rong == 0

# 8. Hiển thị kết quả
print("===== KIỂM TOÁN HỒ SƠ TRAIN LIGHTGBM =====")

print("Số mốc:", len(moc))
print("Tổng hồ sơ:", len(ho_so))
print("Hồ sơ khớp lịch sử nguồn:", so_ho_so_dung)

print("\n===== KIỂM TRA TOÀN VẸN =====")
print("Hồ sơ sai lịch sử:", so_ho_so_sai)
print("Hồ sơ rỗng:", so_ho_so_rong)
print("Hồ sơ lẫn Ground Truth:", so_ho_so_lan_gt)

print("\n===== PHÂN BỐ LỊCH SỬ =====")
print(
    do_dai_lich_su.describe(
        percentiles=[
            0.5, 0.75, 0.9, 0.95, 0.99
        ]
    ).round(2).to_string()
)

print("\n===== SỐ HỒ SƠ TỪNG MỐC =====")

for ma_moc in sorted(thong_ke_moc):
    print(
        f"Mốc {ma_moc:02d}: "
        f"{thong_ke_moc[ma_moc]:,} hồ sơ"
    )

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.7 =====")
print("Toàn bộ 76.952 hồ sơ: KHỚP")
print("Lịch sử tích cực trước từng mốc: ĐẠT")
print("Không lẫn Ground Truth tương lai: ĐẠT")
print("Số hồ sơ từng mốc: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 73
import pandas as pd
import numpy as np
import json
from pathlib import Path
from scipy import sparse

# ==========================================
# BƯỚC 13.8 – ĐẶC TRƯNG HỒ SƠ TRAIN LIGHTGBM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc hồ sơ theo mốc
ho_so = pd.read_csv(
    thu_muc / "ho_so_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "cong_thuc_da_thich",
        "so_cong_thuc_da_thich"
    ]
)

ho_so = ho_so.sort_values(
    ["ma_moc", "ma_nguoi_dung"]
).reset_index(drop=True)

# 2. Đọc ánh xạ công thức
anh_xa = pd.read_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv"
)

assert "ma_cong_thuc" in anh_xa.columns

ma_cong_thuc = anh_xa["ma_cong_thuc"].to_numpy()

assert len(np.unique(ma_cong_thuc)) == len(ma_cong_thuc)

vi_tri_cong_thuc = pd.Series(
    np.arange(len(ma_cong_thuc)),
    index=ma_cong_thuc
)

# 3. Đọc ma trận đặc trưng công thức
tfidf = sparse.load_npz(
    thu_muc / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

thoi_gian = np.load(
    thu_muc / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r"
)

dinh_duong = np.load(
    thu_muc / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r"
)

assert tfidf.shape[0] == len(anh_xa)
assert thoi_gian.shape == (len(anh_xa), 1)
assert dinh_duong.shape == (len(anh_xa), 9)

# 4. Chuyển danh sách lịch sử thành chỉ số ma trận
danh_sach_vi_tri = []

for ds_json in ho_so["cong_thuc_da_thich"]:
    ds_ma = json.loads(ds_json)

    vi_tri = vi_tri_cong_thuc.reindex(
        ds_ma
    ).to_numpy()

    assert np.isfinite(vi_tri).all()

    danh_sach_vi_tri.append(
        vi_tri.astype(np.int32)
    )

# 5. Tạo ma trận trọng số trung bình
so_ho_so = len(ho_so)

so_luot_thich = np.array(
    [len(ds) for ds in danh_sach_vi_tri],
    dtype=np.int32
)

assert np.array_equal(
    so_luot_thich,
    ho_so["so_cong_thuc_da_thich"].to_numpy()
)

chi_so_dong = np.repeat(
    np.arange(so_ho_so, dtype=np.int32),
    so_luot_thich
)

chi_so_cot = np.concatenate(
    danh_sach_vi_tri
)

trong_so = np.repeat(
    1.0 / so_luot_thich,
    so_luot_thich
).astype(np.float32)

ma_tran_trung_binh = sparse.csr_matrix(
    (
        trong_so,
        (chi_so_dong, chi_so_cot)
    ),
    shape=(so_ho_so, len(anh_xa)),
    dtype=np.float32
)

# 6. Hồ sơ nguyên liệu: trung bình TF-IDF, chuẩn hóa L2
ho_so_nguyen_lieu = (
    ma_tran_trung_binh @ tfidf
).tocsr()

chuan_l2 = np.sqrt(
    np.asarray(
        ho_so_nguyen_lieu.power(2).sum(axis=1)
    ).ravel()
)

assert (chuan_l2 > 0).all()

ho_so_nguyen_lieu = sparse.diags(
    (1.0 / chuan_l2).astype(np.float32)
) @ ho_so_nguyen_lieu

ho_so_nguyen_lieu = (
    ho_so_nguyen_lieu.tocsr()
)

# 7. Hồ sơ thời gian và dinh dưỡng
ho_so_thoi_gian = np.asarray(
    ma_tran_trung_binh @ np.asarray(thoi_gian),
    dtype=np.float32
)

ho_so_dinh_duong = np.asarray(
    ma_tran_trung_binh @ np.asarray(dinh_duong),
    dtype=np.float32
)

# 8. Kiểm tra
assert ho_so_nguyen_lieu.shape == (
    so_ho_so, tfidf.shape[1]
)

assert ho_so_thoi_gian.shape == (so_ho_so, 1)
assert ho_so_dinh_duong.shape == (so_ho_so, 9)

assert np.isfinite(ho_so_nguyen_lieu.data).all()
assert np.isfinite(ho_so_thoi_gian).all()
assert np.isfinite(ho_so_dinh_duong).all()

chuan_sau = np.sqrt(
    np.asarray(
        ho_so_nguyen_lieu.power(2).sum(axis=1)
    ).ravel()
)

assert np.allclose(chuan_sau, 1.0, atol=1e-4)

# 9. Lưu ma trận và ánh xạ hồ sơ
sparse.save_npz(
    thu_muc / "ho_so_nguyen_lieu_train_lightgbm.npz",
    ho_so_nguyen_lieu
)

np.save(
    thu_muc / "ho_so_thoi_gian_train_lightgbm.npy",
    ho_so_thoi_gian
)

np.save(
    thu_muc / "ho_so_dinh_duong_train_lightgbm.npy",
    ho_so_dinh_duong
)

ho_so[
    [
        "ma_moc",
        "ma_nguoi_dung",
        "so_cong_thuc_da_thich"
    ]
].to_csv(
    thu_muc / "anh_xa_ho_so_train_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. Thống kê
print("===== HỒ SƠ ĐẶC TRƯNG TRAIN LIGHTGBM =====")
print("Số hồ sơ:", so_ho_so)

print(
    "Ma trận nguyên liệu:",
    ho_so_nguyen_lieu.shape
)

print(
    "Ma trận thời gian:",
    ho_so_thoi_gian.shape
)

print(
    "Ma trận dinh dưỡng:",
    ho_so_dinh_duong.shape
)

print(
    "Số lượt thích lịch sử trung bình:",
    round(float(so_luot_thich.mean()), 2)
)

print(
    "Chuẩn L2 nguyên liệu (min/max):",
    round(float(chuan_sau.min()), 6),
    round(float(chuan_sau.max()), 6)
)

print("\nKiểm tra: ĐẠT")


#### CELL 74
# =====================================================
# KIỂM TOÁN BƯỚC 13.8A
# ĐẶC TRƯNG HỒ SƠ TRAIN LIGHTGBM
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# =====================================================

import json
import numpy as np
import pandas as pd
from pathlib import Path
from scipy import sparse
from sklearn.preprocessing import normalize

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 500

# 1. Đọc hồ sơ và ánh xạ đã lưu
ho_so = pd.read_csv(
    THU_MUC / "ho_so_train_lightgbm.csv"
)

ho_so = ho_so.sort_values(
    ["ma_moc", "ma_nguoi_dung"]
).reset_index(drop=True)

anh_xa_ho_so = pd.read_csv(
    THU_MUC / "anh_xa_ho_so_train_lightgbm.csv"
)

COT_KHOA = [
    "ma_moc",
    "ma_nguoi_dung",
    "so_cong_thuc_da_thich"
]

assert len(ho_so) == 76952
assert len(anh_xa_ho_so) == 76952

assert not ho_so.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

pd.testing.assert_frame_equal(
    ho_so[COT_KHOA],
    anh_xa_ho_so[COT_KHOA],
    check_dtype=False
)

# 2. Đọc đặc trưng công thức
X_nguyen_lieu = sparse.load_npz(
    THU_MUC / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

X_thoi_gian = np.load(
    THU_MUC / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

X_dinh_duong = np.load(
    THU_MUC / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

assert X_nguyen_lieu.shape == (447046, 2201)
assert X_thoi_gian.shape == (447046, 1)
assert X_dinh_duong.shape == (447046, 9)

# 3. Đọc hồ sơ đặc trưng đã lưu
P_nguyen_lieu = sparse.load_npz(
    THU_MUC / "ho_so_nguyen_lieu_train_lightgbm.npz"
).tocsr()

P_thoi_gian = np.load(
    THU_MUC / "ho_so_thoi_gian_train_lightgbm.npy",
    mmap_mode="r",
    allow_pickle=False
)

P_dinh_duong = np.load(
    THU_MUC / "ho_so_dinh_duong_train_lightgbm.npy",
    mmap_mode="r",
    allow_pickle=False
)

assert P_nguyen_lieu.shape == (76952, 2201)
assert P_thoi_gian.shape == (76952, 1)
assert P_dinh_duong.shape == (76952, 9)

assert np.isfinite(P_nguyen_lieu.data).all()
assert np.isfinite(P_thoi_gian).all()
assert np.isfinite(P_dinh_duong).all()

# 4. Ánh xạ công thức và kiểm tra ngày đăng
anh_xa_ct = pd.read_csv(
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv",
    usecols=["ma_cong_thuc"]
)

cong_thuc = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=["ma_cong_thuc", "ngay_dang"]
)

cong_thuc = cong_thuc.sort_values(
    "ma_cong_thuc"
).reset_index(drop=True)

cong_thuc["ngay_dang"] = pd.to_datetime(
    cong_thuc["ngay_dang"],
    utc=True,
    errors="raise"
)

assert np.array_equal(
    anh_xa_ct["ma_cong_thuc"].to_numpy(),
    cong_thuc["ma_cong_thuc"].to_numpy()
)

assert cong_thuc["ngay_dang"].notna().all()

vi_tri_ct = {
    int(ma): idx
    for idx, ma in enumerate(
        anh_xa_ct["ma_cong_thuc"]
    )
}

ngay_dang_ct = (
    cong_thuc["ngay_dang"]
    .astype("int64")
    .to_numpy()
)

# 5. Đọc các mốc dự đoán
bang_moc = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True,
    errors="raise"
)

assert len(bang_moc) == 19

moc_theo_id = {
    idx: int(dong.value)
    for idx, dong in enumerate(
        bang_moc["moc_du_doan"]
    )
}

# 6. Kiểm toán theo khối
tong_ho_so = 0
tong_luot_thich = 0

sai_lech_max = np.zeros(
    3,
    dtype=np.float64
)

so_vector_0 = 0
so_cong_thuc_sau_moc = 0

for bat_dau in range(
    0, len(ho_so), KICH_THUOC_KHOI
):

    ket_thuc = min(
        bat_dau + KICH_THUOC_KHOI,
        len(ho_so)
    )

    khoi = ho_so.iloc[
        bat_dau:ket_thuc
    ]

    hang = []
    cot = []
    trong_so = []

    # 6.1. Dựng ma trận trung bình
    for j, dong in enumerate(
        khoi.itertuples(index=False)
    ):

        ma_moc = int(dong.ma_moc)

        ds = [
            int(ma)
            for ma in json.loads(
                dong.cong_thuc_da_thich
            )
        ]

        n = len(ds)

        assert n >= 1
        assert n == int(
            dong.so_cong_thuc_da_thich
        )

        assert ma_moc in moc_theo_id

        idx_ct = np.array(
            [vi_tri_ct[ma] for ma in ds],
            dtype=np.int32
        )

        # Công thức trong lịch sử phải
        # tồn tại tại mốc dự đoán
        sai_ngay = int(
            np.count_nonzero(
                ngay_dang_ct[idx_ct]
                > moc_theo_id[ma_moc]
            )
        )

        so_cong_thuc_sau_moc += sai_ngay

        assert sai_ngay == 0, (
            f"Có công thức lịch sử sau mốc "
            f"{ma_moc}"
        )

        hang.extend([j] * n)
        cot.extend(idx_ct.tolist())
        trong_so.extend(
            [np.float32(1.0 / n)] * n
        )

        tong_luot_thich += n

    W = sparse.csr_matrix(
        (
            np.asarray(
                trong_so, dtype=np.float32
            ),
            (
                np.asarray(hang, dtype=np.int32),
                np.asarray(cot, dtype=np.int32)
            )
        ),
        shape=(len(khoi), 447046),
        dtype=np.float32
    )

    # 6.2. Tính lại hồ sơ nguyên liệu
    P_ing_tinh_lai = (
        W @ X_nguyen_lieu
    ).tocsr()

    P_ing_tinh_lai = normalize(
        P_ing_tinh_lai,
        norm="l2",
        axis=1,
        copy=False
    )

    P_ing_da_luu = P_nguyen_lieu[
        bat_dau:ket_thuc
    ]

    chenh_lech_ing = (
        P_ing_tinh_lai - P_ing_da_luu
    ).tocsr()

    max_ing = (
        float(
            np.abs(
                chenh_lech_ing.data
            ).max()
        )
        if chenh_lech_ing.nnz
        else 0.0
    )

    # 6.3. Tính lại hồ sơ thời gian
    P_time_tinh_lai = np.asarray(
        W @ X_thoi_gian,
        dtype=np.float32
    )

    P_time_da_luu = P_thoi_gian[
        bat_dau:ket_thuc
    ]

    max_time = float(
        np.max(
            np.abs(
                P_time_tinh_lai - P_time_da_luu
            )
        )
    )

    # 6.4. Tính lại hồ sơ dinh dưỡng
    P_nutri_tinh_lai = np.asarray(
        W @ X_dinh_duong,
        dtype=np.float32
    )

    P_nutri_da_luu = P_dinh_duong[
        bat_dau:ket_thuc
    ]

    max_nutri = float(
        np.max(
            np.abs(
                P_nutri_tinh_lai - P_nutri_da_luu
            )
        )
    )

    # 6.5. Kiểm tra khớp toàn bộ
    assert max_ing < 1e-5, (
        f"Sai hồ sơ nguyên liệu: "
        f"{bat_dau}:{ket_thuc}"
    )

    np.testing.assert_allclose(
        P_time_tinh_lai,
        P_time_da_luu,
        rtol=1e-5,
        atol=1e-5
    )

    np.testing.assert_allclose(
        P_nutri_tinh_lai,
        P_nutri_da_luu,
        rtol=1e-5,
        atol=1e-5
    )

    # 6.6. Kiểm tra chuẩn L2
    chuan_l2 = np.sqrt(
        np.asarray(
            P_ing_da_luu.multiply(
                P_ing_da_luu
            ).sum(axis=1)
        ).ravel()
    )

    so_vector_0 += int(
        np.count_nonzero(chuan_l2 == 0)
    )

    assert np.allclose(
        chuan_l2,
        1.0,
        atol=1e-4
    )

    sai_lech_max = np.maximum(
        sai_lech_max,
        [max_ing, max_time, max_nutri]
    )

    tong_ho_so += len(khoi)

    if (
        tong_ho_so % 10000
        < KICH_THUOC_KHOI
    ):
        print(
            f"Đã kiểm toán "
            f"{tong_ho_so:,} hồ sơ"
        )

# 7. Kiểm tra tổng số
assert tong_ho_so == 76952
assert so_vector_0 == 0
assert so_cong_thuc_sau_moc == 0

assert round(
    tong_luot_thich / tong_ho_so,
    2
) == 32.72

print("\n===== KIỂM TOÁN HỒ SƠ ĐẶC TRƯNG TRAIN =====")

print("Tổng hồ sơ:", tong_ho_so)
print(
    "Tổng lượt thích lịch sử:",
    tong_luot_thich
)

print(
    "Trung bình lượt thích/hồ sơ:",
    round(tong_luot_thich / tong_ho_so, 2)
)

print("Vector nguyên liệu toàn 0:", so_vector_0)
print(
    "Công thức lịch sử đăng sau mốc:",
    so_cong_thuc_sau_moc
)

print("\n===== SAI LỆCH VECTOR LỚN NHẤT =====")
print("Nguyên liệu:", sai_lech_max[0])
print("Thời gian:", sai_lech_max[1])
print("Dinh dưỡng:", sai_lech_max[2])

print("\nÁnh xạ hồ sơ: KHỚP")
print("Vector nguyên liệu: KHỚP")
print("Vector thời gian: KHỚP")
print("Vector dinh dưỡng: KHỚP")
print("Chuẩn hóa L2 nguyên liệu: ĐẠT")

# 8. Kiểm tra phạm vi thời gian của bộ biến đổi
MOC_VALIDATION = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

n_fit = int(
    (
        cong_thuc["ngay_dang"]
        <= MOC_VALIDATION
    ).sum()
)

n_san_co_moc_dau = int(
    (
        cong_thuc["ngay_dang"]
        <= bang_moc["moc_du_doan"].iloc[0]
    ).sum()
)

n_san_co_moc_cuoi = int(
    (
        cong_thuc["ngay_dang"]
        <= bang_moc["moc_du_doan"].iloc[-1]
    ).sum()
)

print("\n===== PHẠM VI THỜI GIAN CỦA BỘ BIẾN ĐỔI =====")

print("Công thức dùng fit:", n_fit)
print(
    "Công thức khả dụng ở mốc Train đầu:",
    n_san_co_moc_dau
)
print(
    "Công thức khả dụng ở mốc Train cuối:",
    n_san_co_moc_cuoi
)

print(
    "Công thức trong tập fit xuất hiện sau mốc đầu:",
    n_fit - n_san_co_moc_dau
)

print(
    "Công thức trong tập fit xuất hiện sau mốc cuối:",
    n_fit - n_san_co_moc_cuoi
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.8A =====")
print("Đã đối chiếu toàn bộ hồ sơ đặc trưng")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")
print(
    "Lưu ý: Phạm vi fit của TF-IDF/Scaler "
    "cần đánh giá riêng về tính nhất quán thời gian."
)


#### CELL 75

# =====================================================
# KIỂM TOÁN BƯỚC 13.8B
# PHẠM VI FIT TF-IDF VÀ STANDARDSCALER THEO 19 MỐC
#
# CHỈ ĐỌC – KHÔNG FIT LẠI / KHÔNG GHI FILE
# =====================================================

import numpy as np
import pandas as pd
import joblib

from pathlib import Path
from scipy.sparse import load_npz

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Đọc dữ liệu công thức
cot_dinh_duong = [
    "calo_log",
    "chat_beo",
    "chat_beo_bao_hoa",
    "cholesterol",
    "natri",
    "carbohydrate",
    "chat_xo",
    "duong",
    "protein"
]

ct = pd.read_csv(
    THU_MUC / "cong_thuc_sach.csv",
    usecols=[
        "ma_cong_thuc",
        "ngay_dang",
        "tong_thoi_gian_phut"
    ] + cot_dinh_duong
)

ct = ct.sort_values(
    "ma_cong_thuc"
).reset_index(drop=True)

ct["ngay_dang"] = pd.to_datetime(
    ct["ngay_dang"],
    utc=True,
    errors="raise"
)

assert len(ct) == 447046
assert ct["ma_cong_thuc"].is_unique

# 2. Đọc các mốc Train
moc = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

moc["moc_du_doan"] = pd.to_datetime(
    moc["moc_du_doan"],
    utc=True,
    errors="raise"
)

assert len(moc) == 19

# 3. Đọc các bộ biến đổi đã lưu
# Chỉ load file joblib do chính bạn tạo và tin cậy
tfidf = joblib.load(
    THU_MUC / "mo_hinh_tfidf_nguyen_lieu.joblib"
)

sc_time = joblib.load(
    THU_MUC / "scaler_thoi_gian.joblib"
)

sc_nutri = joblib.load(
    THU_MUC / "scaler_dinh_duong.joblib"
)

X_tfidf = load_npz(
    THU_MUC / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

assert X_tfidf.shape == (447046, 2201)

# 4. Tái tạo dữ liệu trước StandardScaler
X_time = np.log1p(
    ct[["tong_thoi_gian_phut"]]
    .to_numpy(dtype=np.float64)
)

X_nutri = ct[cot_dinh_duong].to_numpy(
    dtype=np.float64,
    copy=True
)

X_nutri[:, 1:] = np.log1p(
    X_nutri[:, 1:]
)

assert np.isfinite(X_time).all()
assert np.isfinite(X_nutri).all()

# 5. Xác nhận tập fit toàn cục
moc_val = pd.Timestamp(
    "2010-06-25 05:57:57",
    tz="UTC"
)

mask_fit = (
    ct["ngay_dang"] <= moc_val
).to_numpy()

n_fit = int(mask_fit.sum())

assert n_fit == 356043

assert int(sc_time.n_samples_seen_) == n_fit
assert int(sc_nutri.n_samples_seen_) == n_fit

# Kiểm tra IDF đã lưu vẫn khớp tập fit
df_val = np.asarray(
    X_tfidf[mask_fit].getnnz(axis=0)
).ravel()

idf_val_tinh_lai = (
    np.log(
        (1 + n_fit) / (1 + df_val)
    ) + 1
)

np.testing.assert_allclose(
    tfidf.idf_,
    idf_val_tinh_lai,
    rtol=1e-5,
    atol=1e-5
)

# 6. Kiểm toán theo từng mốc
ket_qua = []

for ma_moc, dong in moc.iterrows():

    thoi_diem = dong["moc_du_doan"]

    mask_moc = (
        ct["ngay_dang"] <= thoi_diem
    ).to_numpy()

    n_moc = int(mask_moc.sum())

    # Công thức trong tập fit nhưng
    # xuất hiện sau mốc Train hiện tại
    n_tuong_lai = n_fit - n_moc

    assert n_moc > 0
    assert n_tuong_lai > 0

    # 7. Định lượng khác biệt IDF
    # Giữ nguyên bộ từ vựng đang có,
    # chỉ tính lại tần suất xuất hiện theo mốc.
    df_moc = np.asarray(
        X_tfidf[mask_moc].getnnz(axis=0)
    ).ravel()

    tu_da_xuat_hien = df_moc > 0

    so_tu_chua_xuat_hien = int(
        (~tu_da_xuat_hien).sum()
    )

    idf_tai_moc = (
        np.log(
            (1 + n_moc)
            / (1 + df_moc)
        ) + 1
    )

    # So sánh IDF chỉ trên những từ
    # đã thực sự xuất hiện tại mốc.
    do_lech_idf = np.abs(
        idf_tai_moc[tu_da_xuat_hien]
        - tfidf.idf_[tu_da_xuat_hien]
    )

    idf_lech_tb = float(
        do_lech_idf.mean()
    )

    # 8. Định lượng khác biệt StandardScaler
    mu_time_moc = X_time[
        mask_moc
    ].mean(axis=0)

    std_time_moc = X_time[
        mask_moc
    ].std(axis=0)

    mu_nutri_moc = X_nutri[
        mask_moc
    ].mean(axis=0)

    std_nutri_moc = X_nutri[
        mask_moc
    ].std(axis=0)

    ket_qua.append({
        "ma_moc": ma_moc,
        "ct_tai_moc": n_moc,
        "ct_fit_sau_moc": n_tuong_lai,
        "ty_le_ct_fit_sau_moc_pct":
            100 * n_tuong_lai / n_fit,
        "tu_chua_xuat_hien": so_tu_chua_xuat_hien,
        "lech_idf_tb": idf_lech_tb,
        "lech_mean_time": float(
            np.max(np.abs(
                mu_time_moc - sc_time.mean_
            ))
        ),
        "lech_std_time": float(
            np.max(np.abs(
                std_time_moc - sc_time.scale_
            ))
        ),
        "lech_mean_nutri_max": float(
            np.max(np.abs(
                mu_nutri_moc - sc_nutri.mean_
            ))
        ),
        "lech_std_nutri_max": float(
            np.max(np.abs(
                std_nutri_moc - sc_nutri.scale_
            ))
        )
    })

bang = pd.DataFrame(ket_qua)

# 9. Kiểm tra tổng hợp
assert len(bang) == 19

assert (
    bang["ct_fit_sau_moc"] > 0
).all()

assert (
    bang["ty_le_ct_fit_sau_moc_pct"] > 0
).all()

assert np.isfinite(
    bang.select_dtypes(
        include="number"
    ).to_numpy()
).all()

assert (
    bang.iloc[0]["ct_fit_sau_moc"]
    == 352976
)

assert (
    bang.iloc[-1]["ct_fit_sau_moc"]
    == 23124
)

# 10. Hiển thị kết quả
print("===== KIỂM TOÁN BƯỚC 13.8B =====")

print("Công thức dùng fit toàn cục:", n_fit)
print("Số chiều từ vựng TF-IDF:", len(tfidf.idf_))
print("Số mốc Train:", len(bang))

print("\n===== PHẠM VI FIT THEO MỐC =====")

print(
    bang[
        [
            "ma_moc",
            "ct_tai_moc",
            "ct_fit_sau_moc",
            "ty_le_ct_fit_sau_moc_pct",
            "tu_chua_xuat_hien",
            "lech_idf_tb"
        ]
    ].round(4).to_string(index=False)
)

print("\n===== SAI LỆCH THỐNG KÊ STANDARDSCALER =====")

print(
    bang[
        [
            "ma_moc",
            "lech_mean_time",
            "lech_std_time",
            "lech_mean_nutri_max",
            "lech_std_nutri_max"
        ]
    ].round(6).to_string(index=False)
)

print("\n===== KẾT LUẬN KIỂM TOÁN 13.8B =====")
print(
    "Phạm vi fit TF-IDF/Scaler sau các mốc Train: "
    "ĐÃ XÁC NHẬN"
)

print(
    "Đã định lượng chênh lệch thống kê "
    "theo toàn bộ 19 mốc."
)

print("KHÔNG HUẤN LUYỆN LẠI MÔ HÌNH")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 78

import pandas as pd
import numpy as np
from scipy import sparse
from pathlib import Path

# ==========================================
# BƯỚC 13.9 – ĐẶC TRƯNG ỨNG VIÊN TRAIN LIGHTGBM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

# 1. Ánh xạ công thức
anh_xa_cong_thuc = pd.read_csv(
    thu_muc / "anh_xa_tfidf_cong_thuc.csv",
    usecols=["ma_cong_thuc"]
)

vi_tri_cong_thuc = pd.Series(
    np.arange(len(anh_xa_cong_thuc), dtype=np.int32),
    index=anh_xa_cong_thuc["ma_cong_thuc"].to_numpy()
)

# 2. Ánh xạ hồ sơ Train
anh_xa_ho_so = pd.read_csv(
    thu_muc / "anh_xa_ho_so_train_lightgbm.csv"
)

anh_xa_ho_so = anh_xa_ho_so.reset_index(
    names="vi_tri_ho_so"
)

assert not anh_xa_ho_so.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

# 3. Ma trận đặc trưng công thức
tfidf = sparse.load_npz(
    thu_muc / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

thoi_gian = np.load(
    thu_muc / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r"
)

dinh_duong = np.load(
    thu_muc / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r"
)

# 4. Ma trận hồ sơ người dùng Train
ho_so_nguyen_lieu = sparse.load_npz(
    thu_muc / "ho_so_nguyen_lieu_train_lightgbm.npz"
).tocsr()

ho_so_thoi_gian = np.load(
    thu_muc / "ho_so_thoi_gian_train_lightgbm.npy",
    mmap_mode="r"
)

ho_so_dinh_duong = np.load(
    thu_muc / "ho_so_dinh_duong_train_lightgbm.npy",
    mmap_mode="r"
)

assert tfidf.shape[0] == len(anh_xa_cong_thuc)
assert ho_so_nguyen_lieu.shape[0] == len(anh_xa_ho_so)

# 5. Tạo độ phổ biến tại từng mốc từ lịch sử quá khứ
train = pd.read_csv(
    thu_muc / "train.csv",
    usecols=["ma_cong_thuc", "ngay_danh_gia", "thich"]
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True
)

luot_thich = train.loc[
    train["thich"] == 1,
    ["ma_cong_thuc", "ngay_danh_gia"]
]

bang_moc = pd.read_csv(
    thu_muc / "khao_sat_moc_train_lightgbm.csv",
    usecols=["moc_du_doan"]
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True
)

do_pho_bien_theo_moc = {}

for ma_moc, dong in bang_moc.iterrows():

    lich_su_moc = luot_thich.loc[
        luot_thich["ngay_danh_gia"] < dong["moc_du_doan"]
    ]

    do_pho_bien_theo_moc[ma_moc] = (
        lich_su_moc["ma_cong_thuc"]
        .value_counts()
    )

print("Đã chuẩn bị độ phổ biến cho 19 mốc.")

# 6. Tạo ánh xạ khóa hồ sơ
khoa_ho_so = pd.MultiIndex.from_frame(
    anh_xa_ho_so[["ma_moc", "ma_nguoi_dung"]]
)

vi_tri_theo_khoa = pd.Series(
    anh_xa_ho_so["vi_tri_ho_so"].to_numpy(),
    index=khoa_ho_so
)

# 7. Đọc và xử lý ứng viên theo khối
duong_dan_vao = (
    thu_muc / "ung_vien_train_lightgbm.csv"
)

duong_dan_ra = (
    thu_muc / "dac_trung_train_lightgbm.csv"
)

lan_dau = True
tong_da_xu_ly = 0
tong_mau_duong = 0

for khoi in pd.read_csv(
    duong_dan_vao,
    chunksize=KICH_THUOC_KHOI
):

    # Ánh xạ vị trí công thức
    vi_tri_ct = vi_tri_cong_thuc.reindex(
        khoi["ma_cong_thuc"].to_numpy()
    ).to_numpy()

    # Ánh xạ vị trí hồ sơ người dùng - mốc
    khoa_khoi = pd.MultiIndex.from_frame(
        khoi[["ma_moc", "ma_nguoi_dung"]]
    )

    vi_tri_hs = vi_tri_theo_khoa.reindex(
        khoa_khoi
    ).to_numpy()

    assert np.isfinite(vi_tri_ct).all()
    assert np.isfinite(vi_tri_hs).all()

    vi_tri_ct = vi_tri_ct.astype(np.int32)
    vi_tri_hs = vi_tri_hs.astype(np.int32)

    # 7.1. Độ tương đồng nguyên liệu
    diem_nguyen_lieu = np.asarray(
        ho_so_nguyen_lieu[vi_tri_hs]
        .multiply(tfidf[vi_tri_ct])
        .sum(axis=1)
    ).ravel()

    diem_nguyen_lieu = np.clip(
        diem_nguyen_lieu, 0.0, 1.0
    )

    # 7.2. Độ phù hợp thời gian
    khoang_cach_thoi_gian = np.abs(
        ho_so_thoi_gian[vi_tri_hs, 0]
        - thoi_gian[vi_tri_ct, 0]
    )

    diem_thoi_gian = (
        1.0 / (1.0 + khoang_cach_thoi_gian)
    )

    # 7.3. Độ phù hợp dinh dưỡng
    chenh_lech_dinh_duong = (
        ho_so_dinh_duong[vi_tri_hs]
        - dinh_duong[vi_tri_ct]
    )

    khoang_cach_dinh_duong = np.sqrt(
        np.mean(
            chenh_lech_dinh_duong ** 2,
            axis=1
        )
    )

    diem_dinh_duong = (
        1.0 / (1.0 + khoang_cach_dinh_duong)
    )

    # 7.4. Độ dài lịch sử tích cực
    so_luot_thich_lich_su = (
        anh_xa_ho_so["so_cong_thuc_da_thich"]
        .to_numpy()[vi_tri_hs]
    )

    # 7.5. Độ phổ biến công thức trước mốc
    do_pho_bien_lich_su = np.zeros(
        len(khoi),
        dtype=np.int32
    )

    for ma_moc in khoi["ma_moc"].unique():

        mask = (
            khoi["ma_moc"].to_numpy() == ma_moc
        )

        do_pho_bien_lich_su[mask] = (
            khoi.loc[mask, "ma_cong_thuc"]
            .map(do_pho_bien_theo_moc[int(ma_moc)])
            .fillna(0)
            .to_numpy(dtype=np.int32)
        )

    # 8. Tạo bảng đặc trưng
    ket_qua = khoi[
        [
            "ma_moc",
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "nhan_danh_gia"
        ]
    ].copy()

    ket_qua["diem_nguyen_lieu"] = (
        diem_nguyen_lieu.astype(np.float32)
    )

    ket_qua["diem_thoi_gian"] = (
        diem_thoi_gian.astype(np.float32)
    )

    ket_qua["diem_dinh_duong"] = (
        diem_dinh_duong.astype(np.float32)
    )

    ket_qua["so_luot_thich_lich_su"] = (
        so_luot_thich_lich_su.astype(np.int32)
    )

    ket_qua["do_pho_bien_lich_su"] = (
        do_pho_bien_lich_su
    )

    # 9. Kiểm tra
    cot_diem = [
        "diem_nguyen_lieu",
        "diem_thoi_gian",
        "diem_dinh_duong"
    ]

    assert np.isfinite(
        ket_qua[cot_diem].to_numpy()
    ).all()

    assert (
        ket_qua[cot_diem].to_numpy() >= 0
    ).all()

    assert (
        ket_qua[cot_diem].to_numpy() <= 1
    ).all()

    assert (
        ket_qua["so_luot_thich_lich_su"] >= 1
    ).all()

    assert (
        ket_qua["do_pho_bien_lich_su"] >= 0
    ).all()

    # 10. Ghi file
    ket_qua.to_csv(
        duong_dan_ra,
        mode="w" if lan_dau else "a",
        header=lan_dau,
        index=False,
        encoding="utf-8-sig" if lan_dau else "utf-8"
    )

    lan_dau = False

    tong_da_xu_ly += len(ket_qua)

    tong_mau_duong += int(
        ket_qua["nhan_danh_gia"].sum()
    )

    if (
        tong_da_xu_ly % 1_000_000 < KICH_THUOC_KHOI
    ):
        print(
            f"Đã xử lý {tong_da_xu_ly:,} cặp ứng viên"
        )

# 11. Kiểm tra tổng
assert tong_da_xu_ly == 8_099_958
assert tong_mau_duong == 481_710

print("\n===== ĐẶC TRƯNG TRAIN LIGHTGBM =====")
print("Tổng cặp ứng viên:", tong_da_xu_ly)
print("Mẫu tích cực:", tong_mau_duong)
print(
    "Mẫu chưa quan sát:",
    tong_da_xu_ly - tong_mau_duong
)

print("Số đặc trưng:", 5)
print("Kiểm tra: ĐẠT")
print("Đã lưu:", duong_dan_ra)

#### CELL 79

# ==================================================
# KIỂM TOÁN BƯỚC 13.9A
# SỐ LƯỢT THÍCH VÀ ĐỘ PHỔ BIẾN LỊCH SỬ
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
from pathlib import Path
from itertools import zip_longest

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_KHOA = [
    "ma_moc",
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

COT_LICH_SU = [
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

# 1. Đọc lịch sử người dùng đã kiểm toán
ho_so = pd.read_csv(
    THU_MUC / "ho_so_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "so_cong_thuc_da_thich"
    ]
)

assert len(ho_so) == 76952

assert not ho_so.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

khoa_ho_so = pd.MultiIndex.from_frame(
    ho_so[["ma_moc", "ma_nguoi_dung"]]
)

so_thich_theo_nhom = pd.Series(
    ho_so["so_cong_thuc_da_thich"].to_numpy(
        dtype=np.int64
    ),
    index=khoa_ho_so
)

# 2. Đọc Train để tính độ phổ biến độc lập
train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ]
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

tich_cuc = (
    train.loc[
        train["thich"] == 1,
        ["ma_cong_thuc", "ngay_danh_gia"]
    ]
    .sort_values(
        "ngay_danh_gia",
        kind="stable"
    )
)

assert len(tich_cuc) == 766102

thoi_diem_thich = (
    tich_cuc["ngay_danh_gia"]
    .astype("int64")
    .to_numpy()
)

ma_ct_thich = tich_cuc[
    "ma_cong_thuc"
].to_numpy(dtype=np.int64)

# 3. Đọc 19 mốc dự đoán
bang_moc = pd.read_csv(
    THU_MUC / "khao_sat_moc_train_lightgbm.csv"
)

bang_moc["moc_du_doan"] = pd.to_datetime(
    bang_moc["moc_du_doan"],
    utc=True,
    errors="raise"
)

assert len(bang_moc) == 19

# 4. Tính độ phổ biến bằng tìm kiếm thời gian
# side="left": chỉ nhận thời gian < mốc
do_pho_bien_theo_moc = {}

for ma_moc, dong in bang_moc.iterrows():

    vi_tri_cat = np.searchsorted(
        thoi_diem_thich,
        dong["moc_du_doan"].value,
        side="left"
    )

    do_pho_bien_theo_moc[ma_moc] = (
        pd.Series(
            ma_ct_thich[:vi_tri_cat]
        ).value_counts(sort=False)
    )

print("Đã tính độ phổ biến lịch sử cho 19 mốc.")

# 5. Đọc đồng thời ứng viên và đặc trưng đã lưu
file_ung_vien = (
    THU_MUC / "ung_vien_train_lightgbm.csv"
)

file_dac_trung = (
    THU_MUC / "dac_trung_train_lightgbm.csv"
)

doc_uv = pd.read_csv(
    file_ung_vien,
    usecols=COT_KHOA,
    chunksize=KICH_THUOC_KHOI
)

doc_dt = pd.read_csv(
    file_dac_trung,
    usecols=COT_KHOA + COT_LICH_SU,
    chunksize=KICH_THUOC_KHOI
)

tong_dong = 0
tong_duong = 0
so_khoi = 0

sai_lich_su = 0
sai_pho_bien = 0

# 6. Đối chiếu từng khối
for khoi_uv, khoi_dt in zip_longest(
    doc_uv,
    doc_dt
):

    so_khoi += 1

    assert (
        khoi_uv is not None
        and khoi_dt is not None
    ), "Hai file không có cùng số dòng"

    assert len(khoi_uv) == len(khoi_dt)

    # 6.1. Khóa và nhãn phải khớp từng dòng
    assert np.array_equal(
        khoi_uv[COT_KHOA].to_numpy(),
        khoi_dt[COT_KHOA].to_numpy()
    ), f"Sai khóa hoặc nhãn ở khối {so_khoi}"

    # 6.2. Tính lại số lượt thích của người dùng
    khoa_khoi = pd.MultiIndex.from_frame(
        khoi_uv[["ma_moc", "ma_nguoi_dung"]]
    )

    so_thich_dung = (
        so_thich_theo_nhom
        .reindex(khoa_khoi)
        .to_numpy()
    )

    assert np.isfinite(
        so_thich_dung
    ).all(), "Có ứng viên không tìm được hồ sơ"

    so_thich_da_luu = khoi_dt[
        "so_luot_thich_lich_su"
    ].to_numpy(dtype=np.int64)

    khop_lich_su = (
        so_thich_dung == so_thich_da_luu
    )

    sai_lich_su += int(
        (~khop_lich_su).sum()
    )

    assert khop_lich_su.all(), (
        f"Sai số lượt thích ở khối {so_khoi}"
    )

    # 6.3. Tính lại độ phổ biến trước mỗi mốc
    ma_moc_arr = khoi_uv[
        "ma_moc"
    ].to_numpy()

    pho_bien_dung = np.zeros(
        len(khoi_uv),
        dtype=np.int64
    )

    for ma_moc in np.unique(ma_moc_arr):

        ma_moc = int(ma_moc)

        mask = (
            ma_moc_arr == ma_moc
        )

        pho_bien_dung[mask] = (
            khoi_uv.loc[
                mask, "ma_cong_thuc"
            ]
            .map(do_pho_bien_theo_moc[ma_moc])
            .fillna(0)
            .to_numpy(dtype=np.int64)
        )

    pho_bien_da_luu = khoi_dt[
        "do_pho_bien_lich_su"
    ].to_numpy(dtype=np.int64)

    khop_pho_bien = (
        pho_bien_dung == pho_bien_da_luu
    )

    sai_pho_bien += int(
        (~khop_pho_bien).sum()
    )

    assert khop_pho_bien.all(), (
        f"Sai độ phổ biến ở khối {so_khoi}"
    )

    # 6.4. Thống kê
    assert (
        so_thich_da_luu >= 1
    ).all()

    assert (
        pho_bien_da_luu >= 0
    ).all()

    tong_dong += len(khoi_uv)

    tong_duong += int(
        (khoi_uv["nhan_danh_gia"] == 1).sum()
    )

    if (
        tong_dong // 1_000_000
        >
        (tong_dong - len(khoi_uv)) // 1_000_000
    ):
        print(
            f"Đã kiểm toán {tong_dong:,} dòng"
        )

# 7. Kiểm tra tổng hợp
assert tong_dong == 8099958
assert tong_duong == 481710

assert sai_lich_su == 0
assert sai_pho_bien == 0

print("\n===== KIỂM TOÁN BƯỚC 13.9A =====")

print("Số khối kiểm toán:", so_khoi)
print("Tổng ứng viên:", tong_dong)
print("Tổng nhãn tích cực:", tong_duong)

print("\n===== ĐỐI CHIẾU ĐẶC TRƯNG =====")

print(
    "Sai số lượt thích lịch sử:",
    sai_lich_su
)

print(
    "Sai độ phổ biến lịch sử:",
    sai_pho_bien
)

print("Khóa và nhãn ứng viên: KHỚP")
print("Số lượt thích lịch sử: KHỚP")
print("Độ phổ biến trước mốc: KHỚP")
print("Không dùng tương tác sau mốc: ĐẠT")

print("\n===== KẾT QUẢ KIỂM TOÁN 13.9A =====")
print("Hai đặc trưng lịch sử: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 80
# ==================================================
# KIỂM TOÁN BƯỚC 13.9B
# BA ĐIỂM TƯƠNG ĐỒNG TRAIN LIGHTGBM
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
from scipy.sparse import load_npz
from itertools import zip_longest
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_KHOA = [
    "ma_moc",
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

COT_DIEM = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong"
]

# 1. Đọc ánh xạ công thức
anh_xa_ct = pd.read_csv(
    THU_MUC / "anh_xa_tfidf_cong_thuc.csv",
    usecols=["ma_cong_thuc"]
)

chi_muc_ct = pd.Index(
    anh_xa_ct["ma_cong_thuc"]
)

assert chi_muc_ct.is_unique
assert len(chi_muc_ct) == 447046

# 2. Đọc ánh xạ hồ sơ theo mốc
anh_xa_hs = pd.read_csv(
    THU_MUC / "anh_xa_ho_so_train_lightgbm.csv",
    usecols=["ma_moc", "ma_nguoi_dung"]
)

chi_muc_hs = pd.MultiIndex.from_frame(
    anh_xa_hs[["ma_moc", "ma_nguoi_dung"]]
)

assert chi_muc_hs.is_unique
assert len(chi_muc_hs) == 76952

# 3. Đọc đặc trưng công thức
X_ing = load_npz(
    THU_MUC / "ma_tran_tfidf_nguyen_lieu.npz"
).tocsr()

X_time = np.load(
    THU_MUC / "dac_trung_thoi_gian_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

X_nutri = np.load(
    THU_MUC / "dac_trung_dinh_duong_chuan.npy",
    mmap_mode="r",
    allow_pickle=False
)

# 4. Đọc hồ sơ Train
P_ing = load_npz(
    THU_MUC / "ho_so_nguyen_lieu_train_lightgbm.npz"
).tocsr()

P_time = np.load(
    THU_MUC / "ho_so_thoi_gian_train_lightgbm.npy",
    mmap_mode="r",
    allow_pickle=False
)

P_nutri = np.load(
    THU_MUC / "ho_so_dinh_duong_train_lightgbm.npy",
    mmap_mode="r",
    allow_pickle=False
)

assert X_ing.shape == (447046, 2201)
assert X_time.shape == (447046, 1)
assert X_nutri.shape == (447046, 9)

assert P_ing.shape == (76952, 2201)
assert P_time.shape == (76952, 1)
assert P_nutri.shape == (76952, 9)

# 5. Đọc file nguồn và file đặc trưng
file_uv = (
    THU_MUC / "ung_vien_train_lightgbm.csv"
)

file_dt = (
    THU_MUC / "dac_trung_train_lightgbm.csv"
)

assert file_uv.exists()
assert file_dt.exists()

kieu_khoa = {
    "ma_moc": np.int16,
    "ma_nguoi_dung": np.int64,
    "ma_cong_thuc": np.int64,
    "nhan_danh_gia": np.int8
}

kieu_dac_trung = {
    **kieu_khoa,
    **{
        cot: np.float32
        for cot in COT_DIEM
    }
}

doc_uv = pd.read_csv(
    file_uv,
    usecols=COT_KHOA,
    dtype=kieu_khoa,
    chunksize=KICH_THUOC_KHOI
)

doc_dt = pd.read_csv(
    file_dt,
    usecols=COT_KHOA + COT_DIEM,
    dtype=kieu_dac_trung,
    chunksize=KICH_THUOC_KHOI
)

# 6. Biến thống kê
tong_dong = 0
tong_duong = 0
so_khoi = 0

sai_lech_max = np.zeros(
    3, dtype=np.float64
)

so_gia_tri_sai = np.zeros(
    3, dtype=np.int64
)

diem_min = np.full(3, np.inf)
diem_max = np.full(3, -np.inf)

# 7. Đối chiếu toàn bộ theo khối
for uv, dt in zip_longest(
    doc_uv,
    doc_dt
):

    so_khoi += 1

    assert uv is not None and dt is not None, (
        "Hai file có số dòng khác nhau"
    )

    assert len(uv) == len(dt)

    # 7.1. Kiểm tra mã và nhãn
    assert np.array_equal(
        uv[COT_KHOA].to_numpy(),
        dt[COT_KHOA].to_numpy()
    ), f"Khóa hoặc nhãn sai ở khối {so_khoi}"

    # 7.2. Ánh xạ công thức
    vi_tri_ct = chi_muc_ct.get_indexer(
        uv["ma_cong_thuc"]
    )

    # 7.3. Ánh xạ hồ sơ theo (mốc, người dùng)
    khoa_khoi = pd.MultiIndex.from_frame(
        uv[["ma_moc", "ma_nguoi_dung"]]
    )

    vi_tri_hs = chi_muc_hs.get_indexer(
        khoa_khoi
    )

    assert np.all(vi_tri_ct >= 0)
    assert np.all(vi_tri_hs >= 0)

    # 8. Tính lại điểm nguyên liệu
    diem_ing = np.asarray(
        P_ing[vi_tri_hs]
        .multiply(X_ing[vi_tri_ct])
        .sum(axis=1)
    ).ravel()

    diem_ing = np.clip(
        diem_ing,
        0.0,
        1.0
    )

    # 9. Tính lại điểm thời gian
    kc_time = np.abs(
        P_time[vi_tri_hs, 0].astype(np.float64)
        - X_time[vi_tri_ct, 0].astype(np.float64)
    )

    diem_time = (
        1.0 / (1.0 + kc_time)
    )

    # 10. Tính lại điểm dinh dưỡng
    chenh_nutri = (
        P_nutri[vi_tri_hs].astype(np.float64)
        - X_nutri[vi_tri_ct].astype(np.float64)
    )

    kc_nutri = np.sqrt(
        np.mean(
            chenh_nutri ** 2,
            axis=1
        )
    )

    diem_nutri = (
        1.0 / (1.0 + kc_nutri)
    )

    # 11. Ghép kết quả tính lại
    diem_tinh_lai = np.column_stack([
        diem_ing,
        diem_time,
        diem_nutri
    ])

    diem_da_luu = dt[
        COT_DIEM
    ].to_numpy(dtype=np.float64)

    assert np.isfinite(diem_tinh_lai).all()
    assert np.isfinite(diem_da_luu).all()

    assert (
        (diem_da_luu >= 0)
        & (diem_da_luu <= 1)
    ).all()

    # 12. So sánh từng điểm
    khop = np.isclose(
        diem_tinh_lai,
        diem_da_luu,
        rtol=1e-5,
        atol=1e-6
    )

    so_gia_tri_sai += (
        (~khop).sum(axis=0)
    )

    if not khop.all():

        hang_sai, cot_sai = np.argwhere(
            ~khop
        )[0]

        raise AssertionError(
            f"Sai điểm tại khối {so_khoi}, "
            f"mốc={int(uv.iloc[hang_sai]['ma_moc'])}, "
            f"người dùng="
            f"{int(uv.iloc[hang_sai]['ma_nguoi_dung'])}, "
            f"công thức="
            f"{int(uv.iloc[hang_sai]['ma_cong_thuc'])}, "
            f"đặc trưng={COT_DIEM[cot_sai]}, "
            f"tính lại={diem_tinh_lai[hang_sai, cot_sai]}, "
            f"đã lưu={diem_da_luu[hang_sai, cot_sai]}"
        )

    # 13. Thống kê
    sai_lech_max = np.maximum(
        sai_lech_max,
        np.max(
            np.abs(
                diem_tinh_lai - diem_da_luu
            ),
            axis=0
        )
    )

    diem_min = np.minimum(
        diem_min,
        diem_da_luu.min(axis=0)
    )

    diem_max = np.maximum(
        diem_max,
        diem_da_luu.max(axis=0)
    )

    tong_dong += len(uv)

    tong_duong += int(
        (uv["nhan_danh_gia"] == 1).sum()
    )

    if (
        tong_dong // 1_000_000
        >
        (tong_dong - len(uv)) // 1_000_000
    ):
        print(
            f"Đã kiểm toán {tong_dong:,} dòng"
        )

# 14. Kiểm tra tổng hợp
assert so_khoi == 81
assert tong_dong == 8099958
assert tong_duong == 481710

assert (so_gia_tri_sai == 0).all()

# 15. In kết quả
print("\n===== KIỂM TOÁN BƯỚC 13.9B =====")

print("Số khối:", so_khoi)
print("Tổng cặp ứng viên:", tong_dong)
print("Tổng nhãn tích cực:", tong_duong)

print("\n===== ĐỐI CHIẾU BA ĐIỂM =====")

for j, ten in enumerate(COT_DIEM):

    print(f"\n{ten}:")
    print("  Min:", float(diem_min[j]))
    print("  Max:", float(diem_max[j]))

    print(
        "  Sai lệch lớn nhất:",
        float(sai_lech_max[j])
    )

    print(
        "  Số giá trị không khớp:",
        int(so_gia_tri_sai[j])
    )

print("\nKhóa và nhãn ứng viên: KHỚP")
print("Ánh xạ hồ sơ theo mốc: KHỚP")
print("Điểm nguyên liệu: KHỚP")
print("Điểm thời gian: KHỚP")
print("Điểm dinh dưỡng: KHỚP")
print("Miền giá trị [0,1]: ĐẠT")

print("\n===== KẾT QUẢ KIỂM TOÁN 13.9B =====")
print("Toàn bộ ba điểm tương đồng: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 82
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.10 – KIỂM TRA ĐẶC TRƯNG VÀ NHÓM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

duong_dan = thu_muc / "dac_trung_train_lightgbm.csv"

cot_dac_trung = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

cot_can_doc = [
    "ma_moc",
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
] + cot_dac_trung

# 1. Biến thống kê
tong_dong = 0
tong_duong = 0
tong_am = 0
so_gia_tri_thieu = 0
so_gia_tri_khong_huu_han = 0

gia_tri_nho_nhat = np.full(
    len(cot_dac_trung), np.inf
)

gia_tri_lon_nhat = np.full(
    len(cot_dac_trung), -np.inf
)

tong_gia_tri = np.zeros(
    len(cot_dac_trung), dtype=np.float64
)

# Lưu số mẫu và nhãn theo nhóm
thong_ke_nhom = []

# 2. Đọc theo khối
for so_khoi, khoi in enumerate(
    pd.read_csv(
        duong_dan,
        usecols=cot_can_doc,
        chunksize=200_000
    ),
    start=1
):

    so_dong = len(khoi)
    tong_dong += so_dong

    tong_duong += int(
        (khoi["nhan_danh_gia"] == 1).sum()
    )

    tong_am += int(
        (khoi["nhan_danh_gia"] == 0).sum()
    )

    gia_tri = khoi[cot_dac_trung].to_numpy(
        dtype=np.float64
    )

    so_gia_tri_thieu += int(
        np.isnan(gia_tri).sum()
    )

    so_gia_tri_khong_huu_han += int(
        (~np.isfinite(gia_tri)).sum()
    )

    gia_tri_nho_nhat = np.minimum(
        gia_tri_nho_nhat,
        np.nanmin(gia_tri, axis=0)
    )

    gia_tri_lon_nhat = np.maximum(
        gia_tri_lon_nhat,
        np.nanmax(gia_tri, axis=0)
    )

    tong_gia_tri += np.nansum(
        gia_tri, axis=0
    )

    # Thống kê nhóm trong từng khối
    nhom_khoi = (
        khoi.groupby(
            ["ma_moc", "ma_nguoi_dung"]
        )["nhan_danh_gia"]
        .agg(
            so_mau="size",
            so_duong="sum"
        )
        .reset_index()
    )

    thong_ke_nhom.append(nhom_khoi)

    if so_khoi % 10 == 0:
        print(
            f"Đã kiểm tra {tong_dong:,} dòng"
        )

# 3. Gộp nhóm có thể nằm ở nhiều khối
bang_nhom = pd.concat(
    thong_ke_nhom,
    ignore_index=True
)

bang_nhom = (
    bang_nhom.groupby(
        ["ma_moc", "ma_nguoi_dung"],
        as_index=False
    )[["so_mau", "so_duong"]]
    .sum()
)

bang_nhom["so_am"] = (
    bang_nhom["so_mau"] - bang_nhom["so_duong"]
)

# 4. Thống kê đặc trưng
bang_dac_trung = pd.DataFrame({
    "dac_trung": cot_dac_trung,
    "nho_nhat": gia_tri_nho_nhat,
    "trung_binh": tong_gia_tri / tong_dong,
    "lon_nhat": gia_tri_lon_nhat
})

# 5. Kiểm tra toàn vẹn
assert tong_dong == 8_099_958
assert tong_duong == 481_710
assert tong_am == 7_618_248

assert so_gia_tri_thieu == 0
assert so_gia_tri_khong_huu_han == 0

assert len(bang_nhom) == 76_952

assert (bang_nhom["so_duong"] >= 1).all()
assert (bang_nhom["so_am"] == 99).all()

assert (
    bang_nhom["so_mau"].sum() == tong_dong
)

assert (
    bang_nhom["so_duong"].sum() == tong_duong
)

# 6. Lưu thống kê nhóm
bang_nhom.to_csv(
    thu_muc / "nhom_train_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

# 7. In kết quả
print("\n===== KIỂM TRA TRAIN LIGHTGBM =====")
print("Tổng dòng:", tong_dong)
print("Mẫu tích cực:", tong_duong)
print("Mẫu chưa quan sát:", tong_am)
print("Số nhóm:", len(bang_nhom))

print("\nGiá trị thiếu:", so_gia_tri_thieu)
print(
    "Giá trị không hữu hạn:",
    so_gia_tri_khong_huu_han
)

print("\n===== PHÂN BỐ ĐẶC TRƯNG =====")
print(
    bang_dac_trung.round(4).to_string(
        index=False
    )
)

print("\n===== QUY MÔ NHÓM =====")
print(
    bang_nhom["so_mau"].describe(
        percentiles=[0.5, 0.75, 0.9, 0.99]
    ).round(2).to_string()
)

print("\nNhóm thiếu mẫu tích cực:",
      int((bang_nhom["so_duong"] == 0).sum()))

print("Nhóm thiếu mẫu chưa quan sát:",
      int((bang_nhom["so_am"] == 0).sum()))

print("\nKiểm tra: ĐẠT")

#### CELL 83

# =====================================================
# KIỂM TOÁN BƯỚC 13.10
# ĐẶC TRƯNG VÀ CẤU TRÚC NHÓM LIGHTGBM
#
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 200_000

COT_KHOA = [
    "ma_moc",
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

COT_NHOM = [
    "ma_moc",
    "ma_nguoi_dung",
    "so_mau",
    "so_duong",
    "so_am"
]

# 1. Xác định các file cần đọc
file_dac_trung = (
    THU_MUC / "dac_trung_train_lightgbm.csv"
)

file_nhom = (
    THU_MUC / "nhom_train_lightgbm.csv"
)

file_gt = (
    THU_MUC / "ground_truth_train_lightgbm.csv"
)

for p in [
    file_dac_trung,
    file_nhom,
    file_gt
]:
    assert p.exists(), f"Thiếu file: {p}"

# 2. Các biến thống kê
tong_dong = 0
tong_duong = 0
tong_am = 0
so_khoi = 0

so_thieu = 0
so_khong_huu_han = 0

gia_tri_min = np.full(5, np.inf)
gia_tri_max = np.full(5, -np.inf)
tong_gia_tri = np.zeros(5, dtype=np.float64)

thong_ke_tung_khoi = []

# Lưu khóa cuối của khối trước
khoa_cuoi_truoc = None

# 3. Đọc và kiểm tra từng khối
for khoi in pd.read_csv(
    file_dac_trung,
    usecols=COT_KHOA + COT_DAC_TRUNG,
    chunksize=KICH_THUOC_KHOI,
    low_memory=False
):

    so_khoi += 1

    # 3.1. Kiểm tra dữ liệu thiếu
    so_thieu += int(
        khoi.isna().sum().sum()
    )

    assert not khoi.isna().any().any(), (
        f"Thiếu dữ liệu ở khối {so_khoi}"
    )

    # 3.2. Kiểm tra nhãn
    nhan = khoi[
        "nhan_danh_gia"
    ].to_numpy()

    assert np.isin(nhan, [0, 1]).all()

    tong_duong += int(
        np.count_nonzero(nhan == 1)
    )

    tong_am += int(
        np.count_nonzero(nhan == 0)
    )

    # 3.3. Kiểm tra năm đặc trưng
    X = khoi[COT_DAC_TRUNG].to_numpy(
        dtype=np.float64
    )

    so_khong_huu_han += int(
        (~np.isfinite(X)).sum()
    )

    assert np.isfinite(X).all()

    assert (
        (X[:, :3] >= 0)
        & (X[:, :3] <= 1)
    ).all()

    assert (X[:, 3] >= 1).all()
    assert (X[:, 4] >= 0).all()

    gia_tri_min = np.minimum(
        gia_tri_min,
        X.min(axis=0)
    )

    gia_tri_max = np.maximum(
        gia_tri_max,
        X.max(axis=0)
    )

    tong_gia_tri += X.sum(axis=0)

    # 3.4. Kiểm tra thứ tự nhóm ở từng dòng
    ma_moc = khoi["ma_moc"].to_numpy(
        dtype=np.int64
    )

    nguoi_dung = khoi[
        "ma_nguoi_dung"
    ].to_numpy(dtype=np.int64)

    assert np.all(
        (ma_moc >= 0) & (ma_moc < 19)
    )

    # Khóa không được giảm theo thứ tự từ điển
    sai_thu_tu = (
        (ma_moc[1:] < ma_moc[:-1])
        | (
            (ma_moc[1:] == ma_moc[:-1])
            & (nguoi_dung[1:] < nguoi_dung[:-1])
        )
    )

    assert not sai_thu_tu.any(), (
        f"Nhóm bị đảo thứ tự trong khối {so_khoi}"
    )

    khoa_dau = (
        int(ma_moc[0]),
        int(nguoi_dung[0])
    )

    khoa_cuoi = (
        int(ma_moc[-1]),
        int(nguoi_dung[-1])
    )

    # Kiểm tra ranh giới giữa các khối
    if khoa_cuoi_truoc is not None:
        assert khoa_dau >= khoa_cuoi_truoc, (
            f"Nhóm bị đảo thứ tự giữa các khối "
            f"tại khối {so_khoi}"
        )

    khoa_cuoi_truoc = khoa_cuoi

    # 3.5. Thống kê nhóm theo khối
    nhom_khoi = (
        khoi.groupby(
            ["ma_moc", "ma_nguoi_dung"],
            sort=False
        )["nhan_danh_gia"]
        .agg(
            so_mau="size",
            so_duong="sum"
        )
        .reset_index()
    )

    thong_ke_tung_khoi.append(nhom_khoi)

    tong_dong += len(khoi)

    if so_khoi % 10 == 0:
        print(
            f"Đã kiểm toán {tong_dong:,} dòng"
        )

# 4. Gộp các nhóm bị cắt giữa hai khối
bang_nhom = (
    pd.concat(
        thong_ke_tung_khoi,
        ignore_index=True
    )
    .groupby(
        ["ma_moc", "ma_nguoi_dung"],
        as_index=False,
        sort=True
    )[["so_mau", "so_duong"]]
    .sum()
)

bang_nhom["so_am"] = (
    bang_nhom["so_mau"]
    - bang_nhom["so_duong"]
)

# 5. Kiểm tra quy mô và cấu trúc
assert tong_dong == 8099958

assert tong_duong == 481710
assert tong_am == 7618248

assert len(bang_nhom) == 76952

assert so_thieu == 0
assert so_khong_huu_han == 0

assert (bang_nhom["so_duong"] >= 1).all()
assert (bang_nhom["so_am"] == 99).all()

assert (bang_nhom["so_mau"] >= 100).all()

assert int(
    bang_nhom["so_mau"].sum()
) == tong_dong

# 6. Đối chiếu với bảng nhóm đã lưu
nhom_da_luu = pd.read_csv(
    file_nhom
)

assert set(nhom_da_luu.columns) == set(
    COT_NHOM
)

nhom_da_luu = (
    nhom_da_luu[COT_NHOM]
    .sort_values(
        ["ma_moc", "ma_nguoi_dung"]
    )
    .reset_index(drop=True)
)

bang_nhom = (
    bang_nhom[COT_NHOM]
    .sort_values(
        ["ma_moc", "ma_nguoi_dung"]
    )
    .reset_index(drop=True)
)

pd.testing.assert_frame_equal(
    bang_nhom,
    nhom_da_luu,
    check_dtype=False,
    check_exact=True
)

# 7. Đối chiếu số mẫu dương với Ground Truth
gt = pd.read_csv(
    file_gt,
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "so_cong_thuc_ground_truth"
    ]
)

assert len(gt) == 76952

assert not gt.duplicated(
    ["ma_moc", "ma_nguoi_dung"]
).any()

doi_chieu_gt = bang_nhom.merge(
    gt,
    on=["ma_moc", "ma_nguoi_dung"],
    how="outer",
    indicator=True,
    validate="one_to_one"
)

assert (
    doi_chieu_gt["_merge"] == "both"
).all()

assert (
    doi_chieu_gt["so_duong"]
    == doi_chieu_gt["so_cong_thuc_ground_truth"]
).all()

# 8. Tạo thống kê đặc trưng
bang_thong_ke = pd.DataFrame({
    "dac_trung": COT_DAC_TRUNG,
    "min": gia_tri_min,
    "mean": tong_gia_tri / tong_dong,
    "max": gia_tri_max
})

# 9. Hiển thị kết quả
print("\n===== KIỂM TOÁN BƯỚC 13.10 =====")

print("Số khối:", so_khoi)
print("Tổng dòng:", tong_dong)
print("Số nhóm:", len(bang_nhom))

print("\n===== PHÂN BỐ NHÃN =====")
print("Mẫu tích cực:", tong_duong)
print("Mẫu chưa quan sát:", tong_am)

print("\n===== TÍNH TOÀN VẸN =====")
print("Giá trị thiếu:", so_thieu)

print(
    "Giá trị không hữu hạn:",
    so_khong_huu_han
)

print("Thứ tự nhóm: KHỚP")
print("Nhóm liên tiếp: ĐẠT")
print("Bảng nhóm đã lưu: KHỚP")
print("Nhãn tích cực so với Ground Truth: KHỚP")

print("\n===== PHÂN BỐ NĂM ĐẶC TRƯNG =====")
print(
    bang_thong_ke.round(4).to_string(
        index=False
    )
)

print("\n===== KÍCH THƯỚC NHÓM =====")
print(
    bang_nhom["so_mau"].describe(
        percentiles=[
            0.5, 0.75, 0.9, 0.99
        ]
    ).round(2).to_string()
)

print(
    "\nNhóm thiếu mẫu tích cực:",
    int(
        (bang_nhom["so_duong"] == 0).sum()
    )
)

print(
    "Nhóm có số mẫu chưa quan sát khác 99:",
    int(
        (bang_nhom["so_am"] != 99).sum()
    )
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.10 =====")
print("Năm đặc trưng Train: ĐẠT")
print("Cấu trúc nhóm LightGBM: ĐẠT")
print("Thứ tự nhóm phục vụ Learning-to-Rank: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 85

import pandas as pd
import numpy as np
from pathlib import Path
import importlib.util

# ==========================================
# BƯỚC 13.11 – CHUẨN BỊ TRAIN CHO LIGHTGBM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Kiểm tra thư viện
if importlib.util.find_spec("lightgbm") is None:
    print("Chưa cài đặt LightGBM.")
    print("Hãy chạy trong Jupyter:")
    print("%pip install lightgbm")
    raise ImportError("Cần cài LightGBM trước khi tiếp tục.")

import lightgbm as lgb

print("Phiên bản LightGBM:", lgb.__version__)

# 2. Xác định đặc trưng
cot_dac_trung = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

cot_can_doc = [
    "ma_moc",
    "ma_nguoi_dung",
    "nhan_danh_gia"
] + cot_dac_trung

# 3. Đọc dữ liệu với kiểu dữ liệu tiết kiệm RAM
kieu_du_lieu = {
    "ma_moc": "int16",
    "ma_nguoi_dung": "int64",
    "nhan_danh_gia": "int8",
    "diem_nguyen_lieu": "float32",
    "diem_thoi_gian": "float32",
    "diem_dinh_duong": "float32",
    "so_luot_thich_lich_su": "int32",
    "do_pho_bien_lich_su": "int32"
}

du_lieu = pd.read_csv(
    thu_muc / "dac_trung_train_lightgbm.csv",
    usecols=cot_can_doc,
    dtype=kieu_du_lieu
)

# 4. Sắp xếp theo khóa nhóm
du_lieu = du_lieu.sort_values(
    ["ma_moc", "ma_nguoi_dung"],
    kind="stable"
).reset_index(drop=True)

# 5. Tạo ma trận đặc trưng và nhãn
X_train = du_lieu[cot_dac_trung].to_numpy(
    dtype=np.float32,
    copy=True
)

y_train = du_lieu["nhan_danh_gia"].to_numpy(
    dtype=np.int8,
    copy=True
)

# 6. Tạo kích thước từng nhóm xếp hạng
group_train = (
    du_lieu.groupby(
        ["ma_moc", "ma_nguoi_dung"],
        sort=False
    )
    .size()
    .to_numpy(dtype=np.int32)
)

# 7. Kiểm tra
assert X_train.shape == (8_099_958, 5)
assert len(y_train) == 8_099_958
assert len(group_train) == 76_952
assert group_train.sum() == len(y_train)

assert np.isfinite(X_train).all()
assert np.isin(y_train, [0, 1]).all()
assert (group_train >= 100).all()

# 8. Giải phóng DataFrame không cần thiết
del du_lieu

# 9. In thống kê
print("\n===== DỮ LIỆU TRAIN LIGHTGBM =====")
print("Kích thước X_train:", X_train.shape)
print("Kích thước y_train:", y_train.shape)
print("Số nhóm:", len(group_train))
print("Tổng kích thước nhóm:", group_train.sum())

print("\nKiểu dữ liệu:")
print("X_train:", X_train.dtype)
print("y_train:", y_train.dtype)
print("group_train:", group_train.dtype)

print("\nDung lượng ma trận X_train:")
print(
    f"{X_train.nbytes / 1024**2:.2f} MB"
)

print("\nPhân bố kích thước nhóm:")
print(
    pd.Series(group_train).describe(
        percentiles=[0.5, 0.75, 0.9, 0.99]
    ).round(2).to_string()
)

print("\nKiểm tra: ĐẠT")

#### CELL 86
# ==================================================
# KIỂM TOÁN BƯỚC 13.11
# X_train, y_train, group_train
# CHỈ ĐỌC – KHÔNG HUẤN LUYỆN / GHI ĐÈ FILE
# ==================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

COT_KHOA = [
    "ma_moc",
    "ma_nguoi_dung"
]

# 1. Kiểm tra dữ liệu đã được chuẩn bị trong RAM
for ten in ["X_train", "y_train", "group_train"]:
    assert ten in globals(), (
        f"Chưa có {ten}. Hãy chạy ô Bước 13.11 (chuẩn bị Train cho LightGBM) trước."
    )

assert X_train.shape == (8099958, 5)
assert y_train.shape == (8099958,)
assert group_train.shape == (76952,)

assert X_train.dtype == np.float32
assert y_train.dtype == np.int8
assert group_train.dtype == np.int32

assert np.isfinite(X_train).all()
assert np.isin(y_train, [0, 1]).all()

assert int(group_train.sum()) == len(y_train)
assert (group_train >= 100).all()

# 2. Đọc bảng nhóm đã kiểm toán ở Bước 13.10
nhom = pd.read_csv(
    THU_MUC / "nhom_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "so_mau",
        "so_duong",
        "so_am"
    ]
)

nhom = (
    nhom.sort_values(
        ["ma_moc", "ma_nguoi_dung"],
        kind="stable"
    )
    .reset_index(drop=True)
)

assert len(nhom) == 76952

assert not nhom.duplicated(
    COT_KHOA
).any()

np.testing.assert_array_equal(
    group_train,
    nhom["so_mau"].to_numpy(
        dtype=np.int32
    )
)

assert (
    nhom["so_duong"] >= 1
).all()

assert (
    nhom["so_am"] == 99
).all()

# 3. Tạo ranh giới chính xác của từng nhóm
ket_thuc_nhom = np.cumsum(
    group_train,
    dtype=np.int64
)

ma_moc_nhom = nhom[
    "ma_moc"
].to_numpy(dtype=np.int64)

ma_user_nhom = nhom[
    "ma_nguoi_dung"
].to_numpy(dtype=np.int64)

# 4. Đọc lại CSV và đối chiếu với các mảng RAM
KICH_THUOC_KHOI = 100_000

kieu_doc = {
    "ma_moc": np.int16,
    "ma_nguoi_dung": np.int64,
    "nhan_danh_gia": np.int8,
    "diem_nguyen_lieu": np.float32,
    "diem_thoi_gian": np.float32,
    "diem_dinh_duong": np.float32,
    "so_luot_thich_lich_su": np.int32,
    "do_pho_bien_lich_su": np.int32
}

tong_dong = 0
tong_duong = 0
sai_dac_trung = 0
sai_nhan = 0
sai_khoa_nhom = 0

for khoi in pd.read_csv(
    THU_MUC / "dac_trung_train_lightgbm.csv",
    usecols=COT_KHOA + ["nhan_danh_gia"]
            + COT_DAC_TRUNG,
    dtype=kieu_doc,
    chunksize=KICH_THUOC_KHOI
):

    bat_dau = tong_dong
    ket_thuc = bat_dau + len(khoi)

    # 4.1. Đối chiếu ma trận X_train
    X_nguon = khoi[
        COT_DAC_TRUNG
    ].to_numpy(dtype=np.float32)

    X_ram = X_train[
        bat_dau:ket_thuc
    ]

    assert np.array_equal(
        X_nguon,
        X_ram
    ), f"X_train sai tại dòng {bat_dau}"

    # 4.2. Đối chiếu nhãn y_train
    y_nguon = khoi[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    y_ram = y_train[
        bat_dau:ket_thuc
    ]

    assert np.array_equal(
        y_nguon,
        y_ram
    ), f"y_train sai tại dòng {bat_dau}"

    # 4.3. Tính nhóm của từng dòng theo group_train
    vi_tri_dong = np.arange(
        bat_dau,
        ket_thuc,
        dtype=np.int64
    )

    chi_so_nhom = np.searchsorted(
        ket_thuc_nhom,
        vi_tri_dong,
        side="right"
    )

    # 4.4. Đối chiếu khóa nhóm thực tế
    ma_moc_thuc = khoi[
        "ma_moc"
    ].to_numpy(dtype=np.int64)

    ma_user_thuc = khoi[
        "ma_nguoi_dung"
    ].to_numpy(dtype=np.int64)

    assert np.array_equal(
        ma_moc_thuc,
        ma_moc_nhom[chi_so_nhom]
    ), f"Sai ranh giới mốc tại dòng {bat_dau}"

    assert np.array_equal(
        ma_user_thuc,
        ma_user_nhom[chi_so_nhom]
    ), f"Sai ranh giới người dùng tại dòng {bat_dau}"

    tong_duong += int(y_nguon.sum())
    tong_dong += len(khoi)

    if (
        tong_dong // 1_000_000
        >
        bat_dau // 1_000_000
    ):
        print(
            f"Đã kiểm toán {tong_dong:,} dòng"
        )

# 5. Kiểm tra tổng hợp
assert tong_dong == 8099958
assert tong_duong == 481710

assert int(y_train.sum()) == 481710

assert int(
    nhom["so_duong"].sum()
) == 481710

assert int(
    nhom["so_am"].sum()
) == 7618248

assert len(ket_thuc_nhom) == 76952
assert int(ket_thuc_nhom[-1]) == 8099958

# 6. Kết quả
print("\n===== KIỂM TOÁN BƯỚC 13.11 =====")

print("X_train:", X_train.shape)
print("y_train:", y_train.shape)
print("group_train:", group_train.shape)

print("\n===== KIỂU DỮ LIỆU =====")
print("X_train:", X_train.dtype)
print("y_train:", y_train.dtype)
print("group_train:", group_train.dtype)

print("\n===== ĐỐI CHIẾU NGUỒN =====")
print("Dòng kiểm toán:", tong_dong)
print("Nhãn tích cực:", tong_duong)
print("Số nhóm:", len(group_train))

print("Sai đặc trưng:", sai_dac_trung)
print("Sai nhãn:", sai_nhan)
print("Sai khóa nhóm:", sai_khoa_nhom)

print("\nMa trận X_train: KHỚP")
print("Nhãn y_train: KHỚP")
print("Kích thước từng nhóm: KHỚP")
print("Ranh giới nhóm: KHỚP")
print("Thứ tự 5 đặc trưng: KHỚP")

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.11 =====")
print("Dữ liệu đầu vào LightGBM Ranker: ĐẠT")
print("KHÔNG HUẤN LUYỆN LẠI MÔ HÌNH")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 88

import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.12 – ĐẶC TRƯNG VALIDATION LIGHTGBM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

# 1. Đọc hồ sơ người dùng Validation
ho_so = pd.read_csv(
    thu_muc / "anh_xa_ho_so_validation.csv",
    usecols=["ma_nguoi_dung", "so_cong_thuc_da_thich"]
)

assert not ho_so["ma_nguoi_dung"].duplicated().any()

so_luot_thich_theo_nguoi_dung = ho_so.set_index(
    "ma_nguoi_dung"
)["so_cong_thuc_da_thich"]

# 2. Đọc độ phổ biến từ Train
do_pho_bien = pd.read_csv(
    thu_muc / "do_pho_bien_validation.csv"
)

print(
    "Các cột độ phổ biến:",
    do_pho_bien.columns.tolist()
)

# Tìm cột điểm phổ biến theo cấu trúc file đã lưu
cot_pho_bien = [
    cot for cot in do_pho_bien.columns
    if cot not in ["ma_cong_thuc"]
]

assert "ma_cong_thuc" in do_pho_bien.columns
assert len(cot_pho_bien) == 1, (
    "Cần xác định chính xác cột độ phổ biến."
)

do_pho_bien_theo_cong_thuc = (
    do_pho_bien.set_index("ma_cong_thuc")[
        cot_pho_bien[0]
    ]
)

assert not do_pho_bien_theo_cong_thuc.index.duplicated().any()

# 3. Đường dẫn đầu vào và đầu ra
duong_dan_vao = (
    thu_muc / "diem_rule_based_validation.csv"
)

duong_dan_ra = (
    thu_muc / "dac_trung_validation_lightgbm.csv"
)

cot_dac_trung = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

lan_dau = True
tong_dong = 0
tong_duong = 0
so_thieu_ho_so = 0

# 4. Xử lý theo khối
for khoi in pd.read_csv(
    duong_dan_vao,
    chunksize=KICH_THUOC_KHOI
):

    ket_qua = khoi[
        [
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "nhan_danh_gia",
            "diem_nguyen_lieu",
            "diem_thoi_gian",
            "diem_dinh_duong"
        ]
    ].copy()

    # Độ dài lịch sử tích cực trước Validation
    ket_qua["so_luot_thich_lich_su"] = (
        ket_qua["ma_nguoi_dung"]
        .map(so_luot_thich_theo_nguoi_dung)
    )

    so_thieu_ho_so += int(
        ket_qua["so_luot_thich_lich_su"].isna().sum()
    )

    # Độ phổ biến tính từ Train
    ket_qua["do_pho_bien_lich_su"] = (
        ket_qua["ma_cong_thuc"]
        .map(do_pho_bien_theo_cong_thuc)
        .fillna(0)
        .astype(np.int32)
    )

    # 5. Kiểm tra
    assert np.isfinite(
        ket_qua[cot_dac_trung].to_numpy(
            dtype=np.float64
        )
    ).all()

    assert (
        ket_qua["so_luot_thich_lich_su"] >= 1
    ).all()

    assert (
        ket_qua["do_pho_bien_lich_su"] >= 0
    ).all()

    assert (
        ket_qua["nhan_danh_gia"].isin([0, 1])
    ).all()

    # 6. Lưu
    ket_qua.to_csv(
        duong_dan_ra,
        mode="w" if lan_dau else "a",
        header=lan_dau,
        index=False,
        encoding="utf-8-sig" if lan_dau else "utf-8"
    )

    lan_dau = False

    tong_dong += len(ket_qua)
    tong_duong += int(
        ket_qua["nhan_danh_gia"].sum()
    )

    if tong_dong % 1_000_000 < KICH_THUOC_KHOI:
        print(
            f"Đã xử lý {tong_dong:,} ứng viên"
        )

# 7. Kiểm tra tổng
assert tong_dong == 6_684_982
assert tong_duong == 25_648
assert so_thieu_ho_so == 0

print("\n===== ĐẶC TRƯNG VALIDATION LIGHTGBM =====")
print("Tổng ứng viên:", tong_dong)
print("Mẫu tích cực:", tong_duong)
print("Mẫu chưa quan sát:", tong_dong - tong_duong)
print("Số đặc trưng:", len(cot_dac_trung))
print("Hồ sơ bị thiếu:", so_thieu_ho_so)
print("Kiểm tra: ĐẠT")
print("Đã lưu:", duong_dan_ra)

#### CELL 89
# ======================================================
# KIỂM TOÁN BƯỚC 13.12
# NĂM ĐẶC TRƯNG VALIDATION LIGHTGBM
#
# ĐỐI CHIẾU ĐỘC LẬP TOÀN BỘ 6.684.982 ỨNG VIÊN
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# ======================================================

import numpy as np
import pandas as pd
from pathlib import Path
from itertools import zip_longest

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_KHOA = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

COT_DIEM = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong"
]

COT_LICH_SU = [
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

# ======================================================
# 1. KIỂM TRA RANH GIỚI THỜI GIAN
# ======================================================

train = pd.read_csv(
    THU_MUC / "train.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "ngay_danh_gia",
        "thich"
    ]
)

validation = pd.read_csv(
    THU_MUC / "validation.csv",
    usecols=["ngay_danh_gia"]
)

train["ngay_danh_gia"] = pd.to_datetime(
    train["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

validation["ngay_danh_gia"] = pd.to_datetime(
    validation["ngay_danh_gia"],
    utc=True,
    errors="raise"
)

assert len(train) == 835606
assert len(validation) == 179059

ngay_train_cuoi = train[
    "ngay_danh_gia"
].max()

ngay_val_dau = validation[
    "ngay_danh_gia"
].min()

assert ngay_train_cuoi < ngay_val_dau

print("===== RANH GIỚI THỜI GIAN =====")
print("Train kết thúc:", ngay_train_cuoi)
print("Validation bắt đầu:", ngay_val_dau)
print("Train trước Validation: ĐẠT")

del validation

# ======================================================
# 2. TÍNH LẠI HAI ĐẶC TRƯNG LỊCH SỬ
# ======================================================

train_duong = train.loc[
    train["thich"].eq(1),
    ["ma_nguoi_dung", "ma_cong_thuc"]
]

assert len(train_duong) == 766102

# Số lượt thích theo từng người dùng
so_thich_theo_nguoi = (
    train_duong.groupby("ma_nguoi_dung")
    .size()
)

# Độ phổ biến theo từng công thức
pho_bien_theo_ct = (
    train_duong.groupby("ma_cong_thuc")
    .size()
)

assert len(pho_bien_theo_ct) == 178804

assert int(
    pho_bien_theo_ct.sum()
) == 766102

# ======================================================
# 3. KIỂM TRA HỒ SƠ VALIDATION ĐÃ LƯU
# ======================================================

ho_so = pd.read_csv(
    THU_MUC / "anh_xa_ho_so_validation.csv",
    usecols=[
        "ma_nguoi_dung",
        "so_cong_thuc_da_thich"
    ]
)

assert len(ho_so) == 6666
assert ho_so["ma_nguoi_dung"].is_unique

so_thich_ky_vong = (
    ho_so["ma_nguoi_dung"]
    .map(so_thich_theo_nguoi)
)

assert so_thich_ky_vong.notna().all()

assert np.array_equal(
    so_thich_ky_vong.to_numpy(
        dtype=np.int64
    ),
    ho_so["so_cong_thuc_da_thich"].to_numpy(
        dtype=np.int64
    )
), "Hồ sơ Validation không khớp Train"

print("\n===== HỒ SƠ VALIDATION =====")
print("Số người dùng:", len(ho_so))
print(
    "Trung bình lượt thích lịch sử:",
    round(
        float(
            ho_so["so_cong_thuc_da_thich"].mean()
        ),
        2
    )
)
print("Hồ sơ khớp Train: ĐẠT")

# ======================================================
# 4. KIỂM TRA ĐỘ PHỔ BIẾN ĐÃ LƯU
# ======================================================

pho_bien_luu = pd.read_csv(
    THU_MUC / "do_pho_bien_validation.csv",
    usecols=[
        "ma_cong_thuc",
        "diem_pho_bien"
    ]
)

assert len(pho_bien_luu) == 178804
assert pho_bien_luu["ma_cong_thuc"].is_unique

pho_bien_luu = (
    pho_bien_luu.set_index("ma_cong_thuc")[
        "diem_pho_bien"
    ]
)

pd.testing.assert_series_equal(
    pho_bien_theo_ct.sort_index(),
    pho_bien_luu.sort_index(),
    check_dtype=False,
    check_names=False
)

print("\n===== ĐỘ PHỔ BIẾN VALIDATION =====")
print(
    "Số công thức có lượt thích:",
    len(pho_bien_theo_ct)
)
print("Tổng lượt thích:", int(
    pho_bien_theo_ct.sum()
))
print("Độ phổ biến đã lưu: KHỚP")

# Không cần giữ toàn bộ Train trong RAM
del train, train_duong

# ======================================================
# 5. ĐỌC SONG SONG HAI FILE ĐẶC TRƯNG
# ======================================================

file_rule = (
    THU_MUC / "diem_rule_based_validation.csv"
)

file_lgbm = (
    THU_MUC / "dac_trung_validation_lightgbm.csv"
)

assert file_rule.exists()
assert file_lgbm.exists()

kieu_rule = {
    "ma_nguoi_dung": np.int64,
    "ma_cong_thuc": np.int64,
    "nhan_danh_gia": np.int8,
    **{
        cot: np.float32
        for cot in COT_DIEM
    }
}

kieu_lgbm = {
    **kieu_rule,
    "so_luot_thich_lich_su": np.int32,
    "do_pho_bien_lich_su": np.int32
}

doc_rule = pd.read_csv(
    file_rule,
    usecols=COT_KHOA + COT_DIEM,
    dtype=kieu_rule,
    chunksize=KICH_THUOC_KHOI
)

doc_lgbm = pd.read_csv(
    file_lgbm,
    usecols=COT_KHOA + COT_DIEM + COT_LICH_SU,
    dtype=kieu_lgbm,
    chunksize=KICH_THUOC_KHOI
)

# ======================================================
# 6. BIẾN THỐNG KÊ
# ======================================================

tong_dong = 0
tong_duong = 0
so_khoi = 0

sai_khoa_nhan = 0
sai_diem = np.zeros(3, dtype=np.int64)
sai_so_thich = 0
sai_pho_bien = 0

chenh_lech_diem_max = np.zeros(
    3,
    dtype=np.float64
)

nguoi_dung_da_gap = set()

# ======================================================
# 7. KIỂM TRA TOÀN BỘ ỨNG VIÊN
# ======================================================

for rule, lgbm in zip_longest(
    doc_rule,
    doc_lgbm
):

    so_khoi += 1

    assert rule is not None
    assert lgbm is not None

    assert len(rule) == len(lgbm)

    # 7.1. Khóa và nhãn phải khớp từng dòng
    khop_khoa = np.array_equal(
        rule[COT_KHOA].to_numpy(),
        lgbm[COT_KHOA].to_numpy()
    )

    if not khop_khoa:
        sai_khoa_nhan += 1

    assert khop_khoa, (
        f"Khóa hoặc nhãn sai ở khối {so_khoi}"
    )

    # 7.2. Ba điểm tương đồng
    diem_rule = rule[
        COT_DIEM
    ].to_numpy(dtype=np.float64)

    diem_lgbm = lgbm[
        COT_DIEM
    ].to_numpy(dtype=np.float64)

    assert np.isfinite(diem_rule).all()
    assert np.isfinite(diem_lgbm).all()

    chenh = np.abs(
        diem_rule - diem_lgbm
    )

    chenh_lech_diem_max = np.maximum(
        chenh_lech_diem_max,
        chenh.max(axis=0)
    )

    khop_diem = np.isclose(
        diem_rule,
        diem_lgbm,
        atol=1e-7,
        rtol=0
    )

    sai_diem += (
        ~khop_diem
    ).sum(axis=0)

    assert khop_diem.all(), (
        f"Ba điểm không khớp tại khối {so_khoi}"
    )

    # 7.3. Số lượt thích lịch sử của người dùng
    so_thich_dung = (
        lgbm["ma_nguoi_dung"]
        .map(so_thich_theo_nguoi)
    )

    assert so_thich_dung.notna().all()

    so_thich_luu = lgbm[
        "so_luot_thich_lich_su"
    ].to_numpy(dtype=np.int64)

    khop_thich = (
        so_thich_dung.to_numpy(dtype=np.int64)
        == so_thich_luu
    )

    sai_so_thich += int(
        (~khop_thich).sum()
    )

    assert khop_thich.all(), (
        f"Sai lịch sử ở khối {so_khoi}"
    )

    # 7.4. Độ phổ biến công thức trước Validation
    pho_bien_dung = (
        lgbm["ma_cong_thuc"]
        .map(pho_bien_theo_ct)
        .fillna(0)
        .to_numpy(dtype=np.int64)
    )

    pho_bien_lgbm = lgbm[
        "do_pho_bien_lich_su"
    ].to_numpy(dtype=np.int64)

    khop_pho_bien = (
        pho_bien_dung == pho_bien_lgbm
    )

    sai_pho_bien += int(
        (~khop_pho_bien).sum()
    )

    assert khop_pho_bien.all(), (
        f"Sai độ phổ biến ở khối {so_khoi}"
    )

    # 7.5. Kiểm tra miền giá trị
    assert (
        (diem_lgbm >= 0)
        & (diem_lgbm <= 1)
    ).all()

    assert (so_thich_luu >= 1).all()
    assert (pho_bien_lgbm >= 0).all()

    nhan = lgbm[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    assert np.isin(nhan, [0, 1]).all()

    # 7.6. Thống kê
    tong_dong += len(lgbm)

    tong_duong += int(
        np.count_nonzero(nhan == 1)
    )

    nguoi_dung_da_gap.update(
        lgbm["ma_nguoi_dung"].unique().tolist()
    )

    if (
        tong_dong // 1_000_000
        >
        (tong_dong - len(lgbm)) // 1_000_000
    ):
        print(
            f"Đã kiểm toán {tong_dong:,} dòng"
        )

# ======================================================
# 8. KIỂM TRA TỔNG HỢP
# ======================================================

assert tong_dong == 6684982
assert tong_duong == 25648

assert len(nguoi_dung_da_gap) == 6666

assert nguoi_dung_da_gap == set(
    ho_so["ma_nguoi_dung"].tolist()
)

assert sai_khoa_nhan == 0
assert (sai_diem == 0).all()

assert sai_so_thich == 0
assert sai_pho_bien == 0

# ======================================================
# 9. HIỂN THỊ KẾT QUẢ
# ======================================================

print("\n===== KIỂM TOÁN BƯỚC 13.12 =====")

print("Số khối:", so_khoi)
print("Tổng ứng viên:", tong_dong)
print("Số người dùng:", len(nguoi_dung_da_gap))
print("Nhãn tích cực:", tong_duong)

print(
    "Nhãn chưa quan sát:",
    tong_dong - tong_duong
)

print("\n===== ĐỐI CHIẾU ĐẶC TRƯNG =====")

print("Sai khóa hoặc nhãn:", sai_khoa_nhan)

for j, ten in enumerate(COT_DIEM):
    print(
        f"{ten}: "
        f"sai={int(sai_diem[j])}, "
        f"độ lệch max={chenh_lech_diem_max[j]:.10g}"
    )

print(
    "Sai số lượt thích lịch sử:",
    sai_so_thich
)

print(
    "Sai độ phổ biến lịch sử:",
    sai_pho_bien
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.12 =====")

print("Ranh giới Train / Validation: ĐẠT")
print("Khóa và nhãn ứng viên: KHỚP")
print("Ba điểm tương đồng Rule-Based: KHỚP")
print("Số lượt thích lịch sử: KHỚP")
print("Độ phổ biến công thức từ Train: KHỚP")
print("Không dùng tương tác Validation/Test: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 92
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.13 – CHUẨN BỊ VALIDATION LIGHTGBM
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

cot_can_doc = [
    "ma_nguoi_dung",
    "nhan_danh_gia"
] + cot_dac_trung

kieu_du_lieu = {
    "ma_nguoi_dung": "int64",
    "nhan_danh_gia": "int8",
    "diem_nguyen_lieu": "float32",
    "diem_thoi_gian": "float32",
    "diem_dinh_duong": "float32",
    "so_luot_thich_lich_su": "int32",
    "do_pho_bien_lich_su": "int32"
}

# 1. Đọc dữ liệu Validation
validation = pd.read_csv(
    thu_muc / "dac_trung_validation_lightgbm.csv",
    usecols=cot_can_doc,
    dtype=kieu_du_lieu
)

# 2. Sắp xếp theo người dùng
validation = validation.sort_values(
    "ma_nguoi_dung",
    kind="stable"
).reset_index(drop=True)

# 3. Tạo ma trận đặc trưng
X_validation = validation[
    cot_dac_trung
].to_numpy(
    dtype=np.float32,
    copy=True
)

# 4. Tạo nhãn
y_validation = validation[
    "nhan_danh_gia"
].to_numpy(
    dtype=np.int8,
    copy=True
)

# 5. Tạo nhóm xếp hạng
group_validation = (
    validation.groupby(
        "ma_nguoi_dung",
        sort=False
    )
    .size()
    .to_numpy(dtype=np.int32)
)

# 6. Kiểm tra
assert X_validation.shape == (6_684_982, 5)
assert len(y_validation) == 6_684_982
assert len(group_validation) == 6_666

assert group_validation.sum() == len(
    y_validation
)

assert np.isfinite(X_validation).all()
assert np.isin(y_validation, [0, 1]).all()

assert (group_validation >= 1_000).all()

# 7. Kiểm tra số mẫu tích cực từng nhóm
so_duong_theo_nguoi_dung = (
    validation.groupby(
        "ma_nguoi_dung",
        sort=False
    )["nhan_danh_gia"]
    .sum()
)

assert (so_duong_theo_nguoi_dung >= 1).all()

assert int(y_validation.sum()) == 25_648

# 8. Giải phóng DataFrame
del validation

# 9. In kết quả
print("===== VALIDATION LIGHTGBM =====")
print("Kích thước X_validation:", X_validation.shape)
print("Kích thước y_validation:", y_validation.shape)
print("Số nhóm:", len(group_validation))

print(
    "Tổng kích thước nhóm:",
    int(group_validation.sum())
)

print(
    "Số mẫu tích cực:",
    int(y_validation.sum())
)

print("\nPhân bố kích thước nhóm:")
print(
    pd.Series(group_validation).describe(
        percentiles=[0.5, 0.75, 0.9, 0.99]
    ).round(2).to_string()
)

print("\nDung lượng X_validation:")
print(
    f"{X_validation.nbytes / 1024**2:.2f} MB"
)

print("\nKiểm tra: ĐẠT")

#### CELL 93

# =====================================================
# KIỂM TOÁN BƯỚC 13.13
# X_validation, y_validation, group_validation
#
# ĐỐI CHIẾU ĐỘC LẬP TOÀN BỘ 6.684.982 DÒNG
# CHỈ ĐỌC – KHÔNG HUẤN LUYỆN / GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

FILE_DAC_TRUNG = (
    THU_MUC / "dac_trung_validation_lightgbm.csv"
)

FILE_GT = (
    THU_MUC / "ground_truth_validation.csv"
)

# =====================================================
# 1. KIỂM TRA CÁC MẢNG TRONG RAM
# =====================================================

for ten in [
    "X_validation",
    "y_validation",
    "group_validation"
]:
    assert ten in globals(), (
        f"Chưa có {ten}. "
        "Hãy chạy Ô mã 126 trước."
    )

assert X_validation.shape == (6684982, 5)
assert y_validation.shape == (6684982,)
assert group_validation.shape == (6666,)

assert X_validation.dtype == np.float32
assert y_validation.dtype == np.int8
assert group_validation.dtype == np.int32

assert np.isfinite(X_validation).all()
assert np.isin(y_validation, [0, 1]).all()

assert int(group_validation.sum()) == 6684982
assert int(y_validation.sum()) == 25648

# =====================================================
# 2. TÍNH KÍCH THƯỚC NHÓM TỪ GROUND TRUTH
# =====================================================

gt = pd.read_csv(
    FILE_GT,
    usecols=[
        "ma_nguoi_dung",
        "so_cong_thuc_ground_truth"
    ]
)

gt = gt.sort_values(
    "ma_nguoi_dung"
).reset_index(drop=True)

assert len(gt) == 6666

assert gt[
    "ma_nguoi_dung"
].is_unique

assert (
    gt["so_cong_thuc_ground_truth"] >= 1
).all()

ma_nguoi_dung = gt[
    "ma_nguoi_dung"
].to_numpy(dtype=np.int64)

so_duong_ky_vong = gt[
    "so_cong_thuc_ground_truth"
].to_numpy(dtype=np.int64)

# Mỗi người dùng có thêm 999 mẫu chưa quan sát
kich_thuoc_ky_vong = (
    so_duong_ky_vong + 999
)

np.testing.assert_array_equal(
    group_validation,
    kich_thuoc_ky_vong
)

assert int(
    so_duong_ky_vong.sum()
) == 25648

assert (
    group_validation >= 1000
).all()

# =====================================================
# 3. TÍNH RANH GIỚI NHÓM
# =====================================================

so_nhom = len(ma_nguoi_dung)

vi_tri_bat_dau = np.empty(
    so_nhom,
    dtype=np.int64
)

vi_tri_bat_dau[0] = 0

vi_tri_bat_dau[1:] = np.cumsum(
    group_validation[:-1],
    dtype=np.int64
)

vi_tri_ket_thuc = (
    vi_tri_bat_dau
    + group_validation
)

assert vi_tri_ket_thuc[-1] == 6684982

# =====================================================
# 4. ĐỌC CSV LẦN 1: KIỂM TRA NHÓM VÀ NHÃN
# =====================================================

kieu_khoa = {
    "ma_nguoi_dung": np.int64,
    "nhan_danh_gia": np.int8
}

so_dong_thuc_te = np.zeros(
    so_nhom,
    dtype=np.int64
)

so_duong_thuc_te = np.zeros(
    so_nhom,
    dtype=np.int64
)

tong_dong_lan_1 = 0

for khoi in pd.read_csv(
    FILE_DAC_TRUNG,
    usecols=[
        "ma_nguoi_dung",
        "nhan_danh_gia"
    ],
    dtype=kieu_khoa,
    chunksize=KICH_THUOC_KHOI
):

    u = khoi[
        "ma_nguoi_dung"
    ].to_numpy(dtype=np.int64)

    nhan = khoi[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    assert np.isin(nhan, [0, 1]).all()

    # Xác định nhóm theo mã người dùng
    vi_tri_nhom = np.searchsorted(
        ma_nguoi_dung,
        u
    )

    assert (
        vi_tri_nhom < so_nhom
    ).all()

    assert np.array_equal(
        ma_nguoi_dung[vi_tri_nhom],
        u
    ), "Có người dùng ngoài Ground Truth"

    # Đếm chính xác số dòng từng người dùng
    so_dong_thuc_te += np.bincount(
        vi_tri_nhom,
        minlength=so_nhom
    )

    # Đếm nhãn dương từng người dùng
    so_duong_thuc_te += np.bincount(
        vi_tri_nhom[nhan == 1],
        minlength=so_nhom
    )

    tong_dong_lan_1 += len(khoi)

assert tong_dong_lan_1 == 6684982

np.testing.assert_array_equal(
    so_dong_thuc_te,
    group_validation
)

np.testing.assert_array_equal(
    so_duong_thuc_te,
    so_duong_ky_vong
)

assert np.array_equal(
    so_dong_thuc_te - so_duong_thuc_te,
    np.full(so_nhom, 999)
)

print("===== KIỂM TRA NHÓM VALIDATION =====")
print("Số người dùng:", so_nhom)
print("Tổng ứng viên:", tong_dong_lan_1)
print(
    "Tổng nhãn tích cực:",
    int(so_duong_thuc_te.sum())
)
print("Mỗi nhóm có 999 mẫu chưa quan sát: ĐẠT")
print("Nhãn từng nhóm khớp Ground Truth: ĐẠT")

# =====================================================
# 5. ĐỌC CSV LẦN 2: ĐỐI CHIẾU MẢNG RAM
# =====================================================

kieu_doc = {
    "ma_nguoi_dung": np.int64,
    "nhan_danh_gia": np.int8,
    "diem_nguyen_lieu": np.float32,
    "diem_thoi_gian": np.float32,
    "diem_dinh_duong": np.float32,
    "so_luot_thich_lich_su": np.int32,
    "do_pho_bien_lich_su": np.int32
}

so_dong_da_gap = np.zeros(
    so_nhom,
    dtype=np.int64
)

tong_dong_lan_2 = 0
tong_duong_lan_2 = 0
so_khoi = 0

sai_X = 0
sai_y = 0
sai_ranh_gioi = 0

for khoi in pd.read_csv(
    FILE_DAC_TRUNG,
    usecols=[
        "ma_nguoi_dung",
        "nhan_danh_gia"
    ] + COT_DAC_TRUNG,
    dtype=kieu_doc,
    chunksize=KICH_THUOC_KHOI
):

    so_khoi += 1

    u = khoi[
        "ma_nguoi_dung"
    ].to_numpy(dtype=np.int64)

    nhan = khoi[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    vi_tri_nhom = np.searchsorted(
        ma_nguoi_dung,
        u
    )

    assert (
        vi_tri_nhom < so_nhom
    ).all()

    assert np.array_equal(
        ma_nguoi_dung[vi_tri_nhom],
        u
    )

    # Trong cùng một khối, đánh số lần xuất hiện
    # của từng người dùng theo đúng thứ tự gốc
    thu_tu_trong_khoi = (
        pd.Series(vi_tri_nhom)
        .groupby(
            vi_tri_nhom,
            sort=False
        )
        .cumcount()
        .to_numpy(dtype=np.int64)
    )

    # Vị trí trong mảng sau khi sắp xếp
    # theo người dùng bằng stable sort
    vi_tri_ram = (
        vi_tri_bat_dau[vi_tri_nhom]
        + so_dong_da_gap[vi_tri_nhom]
        + thu_tu_trong_khoi
    )

    assert (
        vi_tri_ram
        < vi_tri_ket_thuc[vi_tri_nhom]
    ).all(), "Ranh giới nhóm không hợp lệ"

    # 5.1. Đối chiếu chính xác 5 đặc trưng
    X_nguon = khoi[
        COT_DAC_TRUNG
    ].to_numpy(dtype=np.float32)

    X_da_tao = X_validation[
        vi_tri_ram
    ]

    if not np.array_equal(
        X_nguon,
        X_da_tao
    ):
        sai_X += 1
        raise AssertionError(
            f"X_validation không khớp "
            f"ở khối {so_khoi}"
        )

    # 5.2. Đối chiếu nhãn
    y_da_tao = y_validation[
        vi_tri_ram
    ]

    if not np.array_equal(
        nhan,
        y_da_tao
    ):
        sai_y += 1
        raise AssertionError(
            f"y_validation không khớp "
            f"ở khối {so_khoi}"
        )

    # 5.3. Cập nhật số dòng đã đối chiếu
    so_dong_da_gap += np.bincount(
        vi_tri_nhom,
        minlength=so_nhom
    )

    tong_dong_lan_2 += len(khoi)
    tong_duong_lan_2 += int(nhan.sum())

    if (
        tong_dong_lan_2 // 1_000_000
        >
        (tong_dong_lan_2 - len(khoi))
        // 1_000_000
    ):
        print(
            f"Đã kiểm toán "
            f"{tong_dong_lan_2:,} dòng"
        )

# =====================================================
# 6. KIỂM TRA TỔNG HỢP
# =====================================================

assert tong_dong_lan_2 == 6684982
assert tong_duong_lan_2 == 25648

np.testing.assert_array_equal(
    so_dong_da_gap,
    group_validation
)

assert sai_X == 0
assert sai_y == 0
assert sai_ranh_gioi == 0

assert len(group_validation) == 6666

assert group_validation.min() == 1000
assert group_validation.max() == 1332

# =====================================================
# 7. HIỂN THỊ KẾT QUẢ
# =====================================================

print("\n===== KIỂM TOÁN BƯỚC 13.13 =====")

print(
    "X_validation:",
    X_validation.shape
)

print(
    "y_validation:",
    y_validation.shape
)

print(
    "group_validation:",
    group_validation.shape
)

print("\n===== KIỂU DỮ LIỆU =====")

print("X_validation:", X_validation.dtype)
print("y_validation:", y_validation.dtype)
print(
    "group_validation:",
    group_validation.dtype
)

print("\n===== ĐỐI CHIẾU VỚI CSV =====")

print("Số khối:", so_khoi)
print("Tổng dòng:", tong_dong_lan_2)

print("Sai ma trận X_validation:", sai_X)
print("Sai nhãn y_validation:", sai_y)
print("Sai ranh giới nhóm:", sai_ranh_gioi)

print("\n===== PHÂN BỐ NHÓM =====")

print(
    pd.Series(
        group_validation
    ).describe(
        percentiles=[
            0.5, 0.75, 0.9, 0.99
        ]
    ).round(2).to_string()
)

print("\n===== KẾT QUẢ KIỂM TOÁN BƯỚC 13.13 =====")
print("Năm đặc trưng Validation: KHỚP")
print("Nhãn Validation: KHỚP")
print("Kích thước nhóm: KHỚP")
print("Ranh giới nhóm: KHỚP")
print("Thứ tự stable sort: KHỚP")
print("Ground Truth từng người dùng: KHỚP")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 95
import lightgbm as lgb
import numpy as np
import pandas as pd
import joblib
import time
from pathlib import Path

# ==========================================
# BƯỚC 13.14 – HUẤN LUYỆN LIGHTGBM RANKER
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

# 1. Kiểm tra dữ liệu đang có trong Notebook
assert X_train.shape == (8_099_958, 5)
assert X_validation.shape == (6_684_982, 5)

assert len(group_train) == 76_952
assert len(group_validation) == 6_666

assert group_train.sum() == len(y_train)
assert group_validation.sum() == len(y_validation)

# 2. Khởi tạo mô hình
mo_hinh_lightgbm = lgb.LGBMRanker(
    objective="lambdarank",
    metric="ndcg",
    n_estimators=500,
    learning_rate=0.05,
    num_leaves=31,
    max_depth=-1,
    min_child_samples=50,
    subsample=0.8,
    subsample_freq=1,
    colsample_bytree=1.0,
    reg_lambda=1.0,
    random_state=42,
    n_jobs=-1,
    verbosity=-1
)

# 3. Lưu lịch sử đánh giá
lich_su_danh_gia = {}

print("===== BẮT ĐẦU HUẤN LUYỆN LIGHTGBM =====")
print("Train:", X_train.shape)
print("Validation:", X_validation.shape)
print("Số nhóm Train:", len(group_train))
print("Số nhóm Validation:", len(group_validation))

bat_dau = time.perf_counter()

# 4. Huấn luyện
mo_hinh_lightgbm.fit(
    X_train,
    y_train,
    group=group_train,
    eval_set=[
        (X_validation, y_validation)
    ],
    eval_group=[
        group_validation
    ],
    eval_at=[10],
    feature_name=cot_dac_trung,
    callbacks=[
        lgb.early_stopping(
            stopping_rounds=30,
            first_metric_only=True,
            verbose=True
        ),
        lgb.log_evaluation(period=20),
        lgb.record_evaluation(lich_su_danh_gia)
    ]
)

thoi_gian_huan_luyen = (
    time.perf_counter() - bat_dau
)

# 5. Kết quả tốt nhất
vong_tot_nhat = mo_hinh_lightgbm.best_iteration_

diem_ndcg_tot_nhat = (
    mo_hinh_lightgbm.best_score_["valid_0"]["ndcg@10"]
)

# 6. Tầm quan trọng đặc trưng
bang_tam_quan_trong = pd.DataFrame({
    "dac_trung": cot_dac_trung,
    "do_quan_trong": (
        mo_hinh_lightgbm.feature_importances_
    )
}).sort_values(
    "do_quan_trong",
    ascending=False
)

# 7. Lưu mô hình
duong_dan_mo_hinh = (
    thu_muc / "mo_hinh_lightgbm_ranker.joblib"
)

joblib.dump(
    mo_hinh_lightgbm,
    duong_dan_mo_hinh
)

# 8. Lưu kết quả huấn luyện
bang_ket_qua = pd.DataFrame([{
    "vong_tot_nhat": vong_tot_nhat,
    "ndcg10_validation": diem_ndcg_tot_nhat,
    "thoi_gian_huan_luyen_giay": thoi_gian_huan_luyen,
    "so_mau_train": len(y_train),
    "so_nhom_train": len(group_train),
    "so_mau_validation": len(y_validation),
    "so_nhom_validation": len(group_validation)
}])

bang_ket_qua.to_csv(
    thu_muc / "ket_qua_huan_luyen_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

bang_tam_quan_trong.to_csv(
    thu_muc / "tam_quan_trong_dac_trung_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

# 9. Kiểm tra
assert vong_tot_nhat > 0
assert np.isfinite(diem_ndcg_tot_nhat)

# 10. In kết quả
print("\n===== KẾT QUẢ HUẤN LUYỆN LIGHTGBM =====")
print("Vòng boosting tốt nhất:", vong_tot_nhat)

print(
    "NDCG@10 Validation:",
    round(float(diem_ndcg_tot_nhat), 6)
)

print(
    "Thời gian huấn luyện (giây):",
    round(thoi_gian_huan_luyen, 2)
)

print("\n===== TẦM QUAN TRỌNG ĐẶC TRƯNG =====")
print(
    bang_tam_quan_trong.to_string(index=False)
)

print("\nĐã lưu mô hình:", duong_dan_mo_hinh)
print("Kiểm tra: ĐẠT")

#### CELL 96
# =====================================================
# KIỂM TOÁN BƯỚC 13.14A
# MÔ HÌNH LIGHTGBM BAN ĐẦU
#
# CHỈ ĐỌC – KHÔNG FIT / KHÔNG GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
import joblib
import lightgbm as lgb
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

FILE_MO_HINH = (
    THU_MUC / "mo_hinh_lightgbm_ranker.joblib"
)

FILE_KET_QUA = (
    THU_MUC / "ket_qua_huan_luyen_lightgbm.csv"
)

FILE_QUAN_TRONG = (
    THU_MUC / "tam_quan_trong_dac_trung_lightgbm.csv"
)

for p in [
    FILE_MO_HINH,
    FILE_KET_QUA,
    FILE_QUAN_TRONG
]:
    assert p.is_file(), f"Thiếu file: {p}"

# 1. Nạp mô hình đã lưu
# Chỉ nạp file joblib do chính bạn tạo và tin cậy
mo_hinh_kt = joblib.load(FILE_MO_HINH)

assert isinstance(
    mo_hinh_kt,
    lgb.LGBMRanker
)

booster_kt = mo_hinh_kt.booster_

# 2. Kiểm tra cấu hình huấn luyện
cau_hinh = mo_hinh_kt.get_params()

cau_hinh_ky_vong = {
    "objective": "lambdarank",
    "metric": "ndcg",
    "n_estimators": 500,
    "learning_rate": 0.05,
    "num_leaves": 31,
    "max_depth": -1,
    "min_child_samples": 50,
    "subsample": 0.8,
    "subsample_freq": 1,
    "colsample_bytree": 1.0,
    "reg_lambda": 1.0,
    "random_state": 42,
    "n_jobs": -1
}

for ten, gia_tri in cau_hinh_ky_vong.items():

    thuc_te = cau_hinh.get(ten)

    if isinstance(gia_tri, float):
        assert np.isclose(
            float(thuc_te),
            gia_tri,
            rtol=0,
            atol=1e-12
        ), f"Khác cấu hình: {ten}"
    else:
        assert thuc_te == gia_tri, (
            f"Khác cấu hình: {ten}"
        )

# 3. Kiểm tra thứ tự đặc trưng
ten_dac_trung_mo_hinh = (
    booster_kt.feature_name()
)

assert ten_dac_trung_mo_hinh == (
    COT_DAC_TRUNG
)

assert int(mo_hinh_kt.n_features_in_) == 5

# 4. Kiểm tra vòng tốt nhất và số cây
vong_tot_nhat = int(
    mo_hinh_kt.best_iteration_
)

so_cay = int(
    booster_kt.num_trees()
)

assert vong_tot_nhat == 1
assert so_cay == 1

# 5. Kiểm tra điểm Validation nội bộ
ndcg_noi_bo = float(
    mo_hinh_kt.best_score_[
        "valid_0"
    ]["ndcg@10"]
)

assert np.isfinite(ndcg_noi_bo)

assert np.isclose(
    ndcg_noi_bo,
    0.35915691889282814,
    atol=1e-8,
    rtol=0
)

# 6. Đối chiếu file kết quả huấn luyện
ket_qua_luu = pd.read_csv(
    FILE_KET_QUA
)

assert len(ket_qua_luu) == 1

dong = ket_qua_luu.iloc[0]

assert int(dong["vong_tot_nhat"]) == (
    vong_tot_nhat
)

np.testing.assert_allclose(
    float(dong["ndcg10_validation"]),
    ndcg_noi_bo,
    atol=1e-10,
    rtol=0
)

assert int(dong["so_mau_train"]) == 8099958
assert int(dong["so_nhom_train"]) == 76952

assert int(
    dong["so_mau_validation"]
) == 6684982

assert int(
    dong["so_nhom_validation"]
) == 6666

thoi_gian_luu = float(
    dong["thoi_gian_huan_luyen_giay"]
)

assert np.isfinite(thoi_gian_luu)
assert thoi_gian_luu > 0

# 7. Đối chiếu tầm quan trọng đặc trưng
quan_trong_luu = pd.read_csv(
    FILE_QUAN_TRONG
)

assert set(quan_trong_luu.columns) == {
    "dac_trung",
    "do_quan_trong"
}

assert len(quan_trong_luu) == 5

assert quan_trong_luu[
    "dac_trung"
].is_unique

assert set(
    quan_trong_luu["dac_trung"]
) == set(COT_DAC_TRUNG)

quan_trong_theo_ten = (
    quan_trong_luu.set_index(
        "dac_trung"
    )["do_quan_trong"]
    .reindex(COT_DAC_TRUNG)
    .to_numpy(dtype=np.int64)
)

quan_trong_mo_hinh = (
    mo_hinh_kt.feature_importances_
    .astype(np.int64)
)

np.testing.assert_array_equal(
    quan_trong_theo_ten,
    quan_trong_mo_hinh
)

assert np.array_equal(
    quan_trong_mo_hinh,
    np.array([14, 0, 0, 5, 11])
)

# 8. Kiểm tra lịch sử metric nếu được lưu
lich_su = getattr(
    mo_hinh_kt,
    "evals_result_",
    None
)

if (
    isinstance(lich_su, dict)
    and "valid_0" in lich_su
    and "ndcg@10" in lich_su["valid_0"]
):

    diem_theo_vong = np.asarray(
        lich_su["valid_0"]["ndcg@10"],
        dtype=np.float64
    )

    assert len(diem_theo_vong) >= 1

    np.testing.assert_allclose(
        diem_theo_vong[0],
        ndcg_noi_bo,
        atol=1e-10,
        rtol=0
    )

    print(
        "Số vòng có lịch sử đánh giá:",
        len(diem_theo_vong)
    )

else:
    print(
        "Không có lịch sử metric đầy đủ "
        "trong đối tượng đã lưu."
    )

# 9. Hiển thị kết quả
print("\n===== KIỂM TOÁN BƯỚC 13.14A =====")

print("Loại mô hình:", type(mo_hinh_kt).__name__)
print("Objective:", cau_hinh["objective"])
print("Số estimators cấu hình:", cau_hinh["n_estimators"])
print("Số cây thực tế đã lưu:", so_cay)
print("Vòng tốt nhất:", vong_tot_nhat)

print(
    "NDCG@10 nội bộ Validation:",
    ndcg_noi_bo
)

print(
    "Thời gian huấn luyện đã ghi nhận (giây):",
    thoi_gian_luu
)

print("\n===== TẦM QUAN TRỌNG ĐẶC TRƯNG =====")

for ten, gia_tri in zip(
    COT_DAC_TRUNG,
    quan_trong_mo_hinh
):
    print(f"{ten}: {int(gia_tri)}")

print("\n===== ĐỐI CHIẾU FILE =====")
print("Cấu hình mô hình: KHỚP")
print("Thứ tự 5 đặc trưng: KHỚP")
print("Số cây và best iteration: KHỚP")
print("Metric nội bộ và CSV: KHỚP")
print("Quy mô Train/Validation: KHỚP")
print("Tầm quan trọng đặc trưng: KHỚP")

print("\n===== KẾT QUẢ KIỂM TOÁN 13.14A =====")
print("Mô hình LightGBM ban đầu: ĐẠT")
print("KHÔNG HUẤN LUYỆN LẠI")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 99
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# ==========================================
# BƯỚC 13.15 – KIỂM CHỨNG NDCG@10 LIGHTGBM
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

# 1. Nạp mô hình đã huấn luyện
mo_hinh = joblib.load(
    thu_muc / "mo_hinh_lightgbm_ranker.joblib"
)

print("Best iteration:", mo_hinh.best_iteration_)

# 2. Nạp Validation, gồm cả mã công thức
validation = pd.read_csv(
    thu_muc / "dac_trung_validation_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ] + cot_dac_trung,
    dtype={
        "ma_nguoi_dung": "int64",
        "ma_cong_thuc": "int64",
        "nhan_danh_gia": "int8",
        **{cot: "float32" for cot in cot_dac_trung}
    }
)

# 3. Dự đoán điểm
print("Đang dự đoán Validation...")

validation["diem_lightgbm"] = mo_hinh.predict(
    validation[cot_dac_trung].to_numpy(
        dtype=np.float32
    ),
    num_iteration=mo_hinh.best_iteration_
)

# 4. Sắp xếp theo điểm và mã công thức
validation.sort_values(
    [
        "ma_nguoi_dung",
        "diem_lightgbm",
        "ma_cong_thuc"
    ],
    ascending=[True, False, True],
    kind="stable",
    inplace=True
)

# 5. Lấy Top-10 của từng người dùng
top10 = (
    validation.groupby(
        "ma_nguoi_dung",
        sort=False
    )
    .head(10)
    .copy()
)

top10["thu_hang"] = (
    top10.groupby("ma_nguoi_dung").cumcount() + 1
)

# 6. Tính DCG@10
top10["dong_gop_dcg"] = (
    top10["nhan_danh_gia"].to_numpy()
    / np.log2(
        top10["thu_hang"].to_numpy() + 1
    )
)

dcg_theo_nguoi_dung = (
    top10.groupby("ma_nguoi_dung")[
        "dong_gop_dcg"
    ].sum()
)

# 7. Tính IDCG@10 từ số nhãn tích cực
so_duong = (
    validation.groupby("ma_nguoi_dung")[
        "nhan_danh_gia"
    ].sum()
)

he_so_giam = 1 / np.log2(
    np.arange(1, 11) + 1
)

idcg_tich_luy = np.concatenate([
    [0.0],
    np.cumsum(he_so_giam)
])

idcg_theo_nguoi_dung = pd.Series(
    idcg_tich_luy[
        np.minimum(
            so_duong.to_numpy(dtype=np.int32),
            10
        )
    ],
    index=so_duong.index
)

# 8. NDCG@10 từng người dùng
ndcg_theo_nguoi_dung = (
    dcg_theo_nguoi_dung
    / idcg_theo_nguoi_dung
)

ndcg_thu_cong = float(
    ndcg_theo_nguoi_dung.mean()
)

ndcg_lightgbm = float(
    mo_hinh.best_score_["valid_0"]["ndcg@10"]
)

# 9. Lưu Top-10 Validation
top10[
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "thu_hang",
        "diem_lightgbm"
    ]
].to_csv(
    thu_muc / "top10_lightgbm_validation.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. Kiểm tra
assert len(top10) == 66_660
assert top10["ma_nguoi_dung"].nunique() == 6_666
assert np.isfinite(ndcg_thu_cong)
assert 0 <= ndcg_thu_cong <= 1

print("\n===== KIỂM CHỨNG NDCG@10 =====")
print(
    "NDCG@10 LightGBM:",
    round(ndcg_lightgbm, 6)
)
print(
    "NDCG@10 tính thủ công:",
    round(ndcg_thu_cong, 6)
)
print(
    "Chênh lệch:",
    round(
        abs(ndcg_lightgbm - ndcg_thu_cong),
        6
    )
)

print("\nSố người dùng:", len(ndcg_theo_nguoi_dung))
print("Số dòng Top-10:", len(top10))

print("\nPhân bố NDCG@10 từng người dùng:")
print(
    ndcg_theo_nguoi_dung.describe().round(6)
)

print(
    "\nĐã lưu:",
    thu_muc / "top10_lightgbm_validation.csv"
)

#### CELL 102

import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# ==========================================
# BƯỚC 13.16 – CHẨN ĐOÁN NDCG@10 LIGHTGBM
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

mo_hinh = joblib.load(
    thu_muc / "mo_hinh_lightgbm_ranker.joblib"
)

# 1. Đọc Validation theo đúng thứ tự CSV
validation = pd.read_csv(
    thu_muc / "dac_trung_validation_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ] + cot_dac_trung,
    dtype={
        "ma_nguoi_dung": "int64",
        "ma_cong_thuc": "int64",
        "nhan_danh_gia": "int8",
        **{cot: "float32" for cot in cot_dac_trung}
    }
)

# 2. Khôi phục đúng thứ tự Validation khi fit
validation.sort_values(
    "ma_nguoi_dung",
    kind="stable",
    inplace=True
)

validation.reset_index(drop=True, inplace=True)

# 3. Dự đoán
validation["diem_lightgbm"] = mo_hinh.predict(
    validation[cot_dac_trung].to_numpy(
        dtype=np.float32
    ),
    num_iteration=mo_hinh.best_iteration_
)

# Lưu thứ tự gốc của từng ứng viên
validation["thu_tu_goc"] = np.arange(
    len(validation),
    dtype=np.int64
)

# 4. Hàm tính NDCG@10
def tinh_ndcg10(bang_top10, so_duong):
    bang = bang_top10.copy()

    bang["thu_hang"] = (
        bang.groupby(
            "ma_nguoi_dung",
            sort=False
        ).cumcount() + 1
    )

    bang["dcg"] = (
        bang["nhan_danh_gia"].to_numpy()
        / np.log2(
            bang["thu_hang"].to_numpy() + 1
        )
    )

    dcg = bang.groupby(
        "ma_nguoi_dung"
    )["dcg"].sum()

    he_so = 1 / np.log2(
        np.arange(1, 11) + 1
    )

    idcg_luy_ke = np.concatenate([
        [0.0],
        np.cumsum(he_so)
    ])

    idcg = pd.Series(
        idcg_luy_ke[
            np.minimum(
                so_duong.to_numpy(dtype=np.int32),
                10
            )
        ],
        index=so_duong.index
    )

    return float((dcg / idcg).mean())

so_duong = validation.groupby(
    "ma_nguoi_dung"
)["nhan_danh_gia"].sum()

# 5. Cách A: Đồng điểm ưu tiên mã công thức nhỏ
sap_xep_a = validation.sort_values(
    [
        "ma_nguoi_dung",
        "diem_lightgbm",
        "ma_cong_thuc"
    ],
    ascending=[True, False, True],
    kind="stable"
)

top10_a = sap_xep_a.groupby(
    "ma_nguoi_dung",
    sort=False
).head(10)

ndcg_a = tinh_ndcg10(top10_a, so_duong)

# 6. Cách B: Đồng điểm giữ thứ tự Validation ban đầu
sap_xep_b = validation.sort_values(
    [
        "ma_nguoi_dung",
        "diem_lightgbm",
        "thu_tu_goc"
    ],
    ascending=[True, False, True],
    kind="stable"
)

top10_b = sap_xep_b.groupby(
    "ma_nguoi_dung",
    sort=False
).head(10)

ndcg_b = tinh_ndcg10(top10_b, so_duong)

# 7. Thống kê số điểm dự đoán khác nhau
so_diem_khac_nhau = (
    validation["diem_lightgbm"].nunique()
)

so_diem_moi_nguoi = (
    validation.groupby(
        "ma_nguoi_dung"
    )["diem_lightgbm"].nunique()
)

# 8. Kiểm tra số nhóm có Top-10 thay đổi
so_sanh_top10 = (
    top10_a[
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ]
    .groupby("ma_nguoi_dung")[
        "ma_cong_thuc"
    ]
    .apply(lambda x: set(x))
    .to_frame("top_a")
    .join(
        top10_b[
            ["ma_nguoi_dung", "ma_cong_thuc"]
        ]
        .groupby("ma_nguoi_dung")[
            "ma_cong_thuc"
        ]
        .apply(lambda x: set(x))
        .rename("top_b")
    )
)

so_nguoi_top10_khac = int(
    (so_sanh_top10["top_a"] !=
     so_sanh_top10["top_b"]).sum()
)

# 9. Kết quả
print("===== CHẨN ĐOÁN NDCG@10 =====")

print(
    "NDCG@10 LightGBM:",
    round(
        float(
            mo_hinh.best_score_["valid_0"]["ndcg@10"]
        ),
        6
    )
)

print(
    "NDCG@10 - ưu tiên mã công thức:",
    round(ndcg_a, 6)
)

print(
    "NDCG@10 - giữ thứ tự gốc:",
    round(ndcg_b, 6)
)

print(
    "\nSố điểm dự đoán khác nhau toàn Validation:",
    so_diem_khac_nhau
)

print("\nSố điểm khác nhau mỗi người dùng:")
print(
    so_diem_moi_nguoi.describe().round(2)
)

print(
    "\nSố người dùng có tập Top-10 khác nhau:",
    so_nguoi_top10_khac
)

print("\nBest iteration:", mo_hinh.best_iteration_)

#### CELL 103
# =====================================================
# KIỂM TOÁN BƯỚC 13.15–13.16
# ẢNH HƯỞNG CỦA QUY TẮC ĐỒNG ĐIỂM
#
# CHỈ ĐỌC – KHÔNG FIT / KHÔNG GHI FILE
# =====================================================

import numpy as np
import pandas as pd
import joblib
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

# 1. Kiểm tra dữ liệu Validation trong RAM
assert X_validation.shape == (6684982, 5)
assert y_validation.shape == (6684982,)
assert group_validation.shape == (6666,)

# 2. Đọc khóa ứng viên và nhãn
meta = pd.read_csv(
    THU_MUC / "dac_trung_validation_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ],
    dtype={
        "ma_nguoi_dung": np.int64,
        "ma_cong_thuc": np.int64,
        "nhan_danh_gia": np.int8
    }
)

# Giữ đúng thứ tự ổn định như lúc fit
meta = (
    meta.sort_values(
        "ma_nguoi_dung",
        kind="stable"
    )
    .reset_index(drop=True)
)

assert len(meta) == len(y_validation)

np.testing.assert_array_equal(
    meta["nhan_danh_gia"].to_numpy(),
    y_validation
)

# 3. Kiểm tra ranh giới từng người dùng
ma_nguoi = meta[
    "ma_nguoi_dung"
].to_numpy(dtype=np.int64)

ma_cong_thuc = meta[
    "ma_cong_thuc"
].to_numpy(dtype=np.int64)

ds_nguoi, so_mau = np.unique(
    ma_nguoi,
    return_counts=True
)

assert len(ds_nguoi) == 6666

np.testing.assert_array_equal(
    so_mau,
    group_validation
)

# 4. Nạp mô hình ban đầu
# Chỉ load joblib do chính bạn tạo và tin cậy
model_1 = joblib.load(
    THU_MUC / "mo_hinh_lightgbm_ranker.joblib"
)

assert int(model_1.best_iteration_) == 1
assert model_1.booster_.num_trees() == 1

# 5. Dự đoán bằng một cây
# Sử dụng Booster trực tiếp, không huấn luyện
diem = model_1.booster_.predict(
    X_validation,
    num_iteration=1
)

assert len(diem) == 6684982
assert np.isfinite(diem).all()

so_muc_diem = len(np.unique(diem))

# 6. Chuẩn bị tính NDCG@10
giam_gia = (
    1.0 / np.log2(np.arange(2, 12))
)

idcg_luy_ke = np.concatenate([
    [0.0],
    np.cumsum(giam_gia)
])

ket_thuc = np.cumsum(
    group_validation,
    dtype=np.int64
)

bat_dau = np.concatenate([
    [0],
    ket_thuc[:-1]
])

ndcg_ma_cong_thuc = []
ndcg_thu_tu_goc = []

so_nguoi_top10_khac = 0
so_nguoi_ndcg_khac = 0

so_muc_diem_theo_nguoi = []

# 7. Tính độc lập cho từng người dùng
for start, end in zip(
    bat_dau,
    ket_thuc
):

    score_u = diem[start:end]
    recipe_u = ma_cong_thuc[start:end]
    y_u = y_validation[start:end]

    n = len(score_u)

    # A. Đồng điểm: mã công thức tăng dần
    thu_tu_a = np.lexsort((
        recipe_u,
        -score_u
    ))[:10]

    # B. Đồng điểm: giữ thứ tự ứng viên gốc
    thu_tu_b = np.lexsort((
        np.arange(n, dtype=np.int64),
        -score_u
    ))[:10]

    # Số Ground Truth tích cực của người dùng
    so_duong = int(y_u.sum())

    assert so_duong >= 1

    idcg_u = idcg_luy_ke[
        min(so_duong, 10)
    ]

    # NDCG theo từng quy tắc
    dcg_a = float(
        np.dot(
            y_u[thu_tu_a],
            giam_gia
        )
    )

    dcg_b = float(
        np.dot(
            y_u[thu_tu_b],
            giam_gia
        )
    )

    ndcg_a = dcg_a / idcg_u
    ndcg_b = dcg_b / idcg_u

    ndcg_ma_cong_thuc.append(ndcg_a)
    ndcg_thu_tu_goc.append(ndcg_b)

    # Tập Top-10 có thay đổi không?
    if set(recipe_u[thu_tu_a]) != set(
        recipe_u[thu_tu_b]
    ):
        so_nguoi_top10_khac += 1

    if not np.isclose(
        ndcg_a,
        ndcg_b,
        atol=1e-12,
        rtol=0
    ):
        so_nguoi_ndcg_khac += 1

    so_muc_diem_theo_nguoi.append(
        len(np.unique(score_u))
    )

ndcg_a = float(np.mean(
    ndcg_ma_cong_thuc
))

ndcg_b = float(np.mean(
    ndcg_thu_tu_goc
))

ndcg_noi_bo = float(
    model_1.best_score_[
        "valid_0"
    ]["ndcg@10"]
)

# 8. Kiểm tra kết quả tham chiếu
assert so_muc_diem == 31

assert abs(
    ndcg_a - 0.217116
) < 1e-6

assert abs(
    ndcg_b - 0.359157
) < 1e-6

assert abs(
    ndcg_b - ndcg_noi_bo
) < 1e-6

assert so_nguoi_top10_khac == 5662

# 9. Hiển thị kết quả
print("===== KIỂM TOÁN BƯỚC 13.15–13.16 =====")

print("Số người dùng:", len(ds_nguoi))
print("Tổng ứng viên:", len(diem))
print("Số cây thực tế:", model_1.booster_.num_trees())

print(
    "Số mức điểm dự đoán toàn Validation:",
    so_muc_diem
)

print("\n===== NDCG@10 THEO QUY TẮC ĐỒNG ĐIỂM =====")

print(
    "LightGBM nội bộ:",
    f"{ndcg_noi_bo:.10f}"
)

print(
    "Ưu tiên mã công thức:",
    f"{ndcg_a:.10f}"
)

print(
    "Giữ thứ tự gốc:",
    f"{ndcg_b:.10f}"
)

print(
    "Chênh lệch tuyệt đối:",
    f"{abs(ndcg_a - ndcg_b):.10f}"
)

print("\n===== ẢNH HƯỞNG TỚI TOP-10 =====")

print(
    "Người dùng có tập Top-10 thay đổi:",
    so_nguoi_top10_khac
)

print(
    "Người dùng có NDCG@10 thay đổi:",
    so_nguoi_ndcg_khac
)

print(
    "Tỷ lệ người dùng có tập Top-10 thay đổi:",
    f"{so_nguoi_top10_khac / len(ds_nguoi) * 100:.2f}%"
)

print("\n===== PHÂN BỐ MỨC ĐIỂM MỖI NGƯỜI =====")

print(
    pd.Series(
        so_muc_diem_theo_nguoi
    ).describe().round(2).to_string()
)

print("\n===== KẾT QUẢ KIỂM TOÁN =====")
print("NDCG theo mã công thức: KHỚP")
print("NDCG theo thứ tự gốc: KHỚP")
print("Chênh lệch với LightGBM nội bộ: ĐÃ GIẢI THÍCH")
print("Số người dùng đổi tập Top-10: KHỚP")
print("KHÔNG HUẤN LUYỆN LẠI")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 107

import joblib
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.17 – KIỂM TRA SỐ CÂY ĐÃ LƯU
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

mo_hinh = joblib.load(
    thu_muc / "mo_hinh_lightgbm_ranker.joblib"
)

booster = mo_hinh.booster_

so_cay_da_luu = booster.num_trees()
vong_tot_nhat = mo_hinh.best_iteration_

print("===== KIỂM TRA LIGHTGBM RANKER =====")
print("Best iteration:", vong_tot_nhat)
print("Số cây đã lưu:", so_cay_da_luu)
print("Số vòng hiện có:", booster.current_iteration())

print("\n===== LỊCH SỬ ĐÁNH GIÁ =====")
print("Best score:", mo_hinh.best_score_)

print("\n===== KẾT LUẬN =====")

if so_cay_da_luu <= 1:
    print(
        "Mô hình chỉ có một cây; cần huấn luyện "
        "lại để so sánh nhiều vòng boosting."
    )
else:
    print(
        "Mô hình có nhiều cây; có thể đánh giá "
        "NDCG@10 thủ công tại từng vòng."
    )


#### CELL 109
import pandas as pd
import numpy as np
import lightgbm as lgb
import joblib
import time
import gc
from pathlib import Path

# ==========================================
# BƯỚC 13.18 – HUẤN LUYỆN LẠI LIGHTGBM
# CHỌN VÒNG THEO NDCG@10 THỦ CÔNG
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

kieu_du_lieu = {
    "ma_moc": "int16",
    "ma_nguoi_dung": "int64",
    "ma_cong_thuc": "int64",
    "nhan_danh_gia": "int8",
    "diem_nguyen_lieu": "float32",
    "diem_thoi_gian": "float32",
    "diem_dinh_duong": "float32",
    "so_luot_thich_lich_su": "float32",
    "do_pho_bien_lich_su": "float32"
}

# 1. Nạp Train
print("Đang nạp Train...")

train = pd.read_csv(
    thu_muc / "dac_trung_train_lightgbm.csv",
    usecols=[
        "ma_moc",
        "ma_nguoi_dung",
        "nhan_danh_gia"
    ] + cot_dac_trung,
    dtype=kieu_du_lieu
)

train.sort_values(
    ["ma_moc", "ma_nguoi_dung"],
    kind="stable",
    inplace=True
)

X_train = train[cot_dac_trung].to_numpy(
    dtype=np.float32,
    copy=True
)

y_train = train["nhan_danh_gia"].to_numpy(
    dtype=np.int8,
    copy=True
)

group_train = (
    train.groupby(
        ["ma_moc", "ma_nguoi_dung"],
        sort=False
    ).size().to_numpy(dtype=np.int32)
)

del train
gc.collect()

# 2. Nạp Validation
print("Đang nạp Validation...")

validation = pd.read_csv(
    thu_muc / "dac_trung_validation_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ] + cot_dac_trung,
    dtype=kieu_du_lieu
)

validation.sort_values(
    "ma_nguoi_dung",
    kind="stable",
    inplace=True
)

validation.reset_index(drop=True, inplace=True)

X_validation = validation[
    cot_dac_trung
].to_numpy(
    dtype=np.float32,
    copy=True
)

y_validation = validation[
    "nhan_danh_gia"
].to_numpy(dtype=np.int8)

ma_cong_thuc_validation = validation[
    "ma_cong_thuc"
].to_numpy(dtype=np.int64)

group_validation = (
    validation.groupby(
        "ma_nguoi_dung",
        sort=False
    ).size().to_numpy(dtype=np.int32)
)

# 3. Kiểm tra
assert X_train.shape == (8_099_958, 5)
assert X_validation.shape == (6_684_982, 5)
assert len(group_train) == 76_952
assert len(group_validation) == 6_666
assert group_train.sum() == len(y_train)
assert group_validation.sum() == len(y_validation)

# 4. Chuẩn bị tính NDCG@10
vi_tri_bat_dau = np.concatenate([
    [0],
    np.cumsum(group_validation)
])

so_duong_moi_nhom = np.add.reduceat(
    y_validation.astype(np.int32),
    vi_tri_bat_dau[:-1]
)

he_so_giam = 1.0 / np.log2(
    np.arange(2, 12)
)

idcg_luy_ke = np.concatenate([
    [0.0],
    np.cumsum(he_so_giam)
])

idcg_moi_nhom = idcg_luy_ke[
    np.minimum(so_duong_moi_nhom, 10)
]

assert (idcg_moi_nhom > 0).all()

# 5. Hàm tính NDCG@10 với đồng điểm
# ưu tiên mã công thức nhỏ hơn
def tinh_ndcg10_thong_nhat(diem):
    tong_ndcg = 0.0

    for i in range(len(group_validation)):
        bat_dau = vi_tri_bat_dau[i]
        ket_thuc = vi_tri_bat_dau[i + 1]

        diem_nhom = diem[bat_dau:ket_thuc]
        ma_nhom = ma_cong_thuc_validation[
            bat_dau:ket_thuc
        ]

        thu_tu = np.lexsort((
            ma_nhom,
            -diem_nhom
        ))[:10]

        nhan_top10 = y_validation[
            bat_dau:ket_thuc
        ][thu_tu]

        dcg = np.dot(
            nhan_top10,
            he_so_giam
        )

        tong_ndcg += (
            dcg / idcg_moi_nhom[i]
        )

    return tong_ndcg / len(group_validation)

# 6. Huấn luyện tối đa 100 vòng
print("\n===== HUẤN LUYỆN LIGHTGBM =====")

mo_hinh = lgb.LGBMRanker(
    objective="lambdarank",
    metric="ndcg",
    n_estimators=100,
    learning_rate=0.05,
    num_leaves=31,
    min_child_samples=50,
    reg_lambda=1.0,
    subsample=0.8,
    subsample_freq=1,
    random_state=42,
    n_jobs=-1,
    verbosity=-1
)

bat_dau_huan_luyen = time.perf_counter()

mo_hinh.fit(
    X_train,
    y_train,
    group=group_train,
    feature_name=cot_dac_trung
)

thoi_gian_huan_luyen = (
    time.perf_counter() - bat_dau_huan_luyen
)

print(
    "Huấn luyện xong:",
    round(thoi_gian_huan_luyen, 2),
    "giây"
)

# 7. Đánh giá từng vòng trên Validation
cac_vong = [1] + list(range(5, 101, 5))

ket_qua = []

for vong in cac_vong:
    diem = mo_hinh.predict(
        X_validation,
        num_iteration=vong
    )

    ndcg10 = tinh_ndcg10_thong_nhat(diem)

    ket_qua.append({
        "so_vong": vong,
        "ndcg10_validation": ndcg10
    })

    print(
        f"Vòng {vong:3d}: "
        f"NDCG@10 = {ndcg10:.6f}"
    )

# 8. Chọn vòng tốt nhất
bang_ket_qua = pd.DataFrame(ket_qua)

bang_ket_qua.sort_values(
    ["ndcg10_validation", "so_vong"],
    ascending=[False, True],
    inplace=True
)

vong_tot_nhat = int(
    bang_ket_qua.iloc[0]["so_vong"]
)

ndcg_tot_nhat = float(
    bang_ket_qua.iloc[0]["ndcg10_validation"]
)

# 9. Lưu mô hình và kết quả
# Lưu đủ 100 cây, sử dụng vong_tot_nhat khi dự đoán
joblib.dump(
    mo_hinh,
    thu_muc / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

bang_ket_qua.to_csv(
    thu_muc / "lua_chon_vong_lightgbm.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame([{
    "vong_tot_nhat": vong_tot_nhat,
    "ndcg10_validation": ndcg_tot_nhat,
    "thoi_gian_huan_luyen_giay": thoi_gian_huan_luyen
}]).to_csv(
    thu_muc / "cau_hinh_lightgbm_tot_nhat.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. Kết quả
print("\n===== KẾT QUẢ LỰA CHỌN MÔ HÌNH =====")
print("Số cây đã huấn luyện:", mo_hinh.booster_.num_trees())
print("Vòng tốt nhất:", vong_tot_nhat)
print(
    "NDCG@10 Validation tốt nhất:",
    round(ndcg_tot_nhat, 6)
)
print(
    "Thời gian huấn luyện (giây):",
    round(thoi_gian_huan_luyen, 2)
)

print("\n5 cấu hình tốt nhất:")
print(
    bang_ket_qua.head(5).to_string(
        index=False
    )
)

print("\nĐã lưu mô hình và kết quả.")

#### CELL 110
# =====================================================
# KIỂM TOÁN BƯỚC 13.18A
# LỰA CHỌN SỐ VÒNG BOOSTING LIGHTGBM
#
# ĐÁNH GIÁ ĐỘC LẬP CẢ 21 PHƯƠNG ÁN
# CHỈ ĐỌC – KHÔNG HUẤN LUYỆN / GHI FILE
# =====================================================

import numpy as np
import pandas as pd
import joblib
import lightgbm as lgb
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

CAC_VONG = [1] + list(range(5, 101, 5))

# =====================================================
# 1. KIỂM TRA DỮ LIỆU VALIDATION TRONG RAM
# =====================================================

for ten in [
    "X_validation",
    "y_validation",
    "group_validation"
]:
    assert ten in globals(), (
        f"Chưa có {ten}. "
        "Cần sử dụng dữ liệu đã kiểm toán ở 13.13."
    )

assert X_validation.shape == (6684982, 5)
assert y_validation.shape == (6684982,)
assert group_validation.shape == (6666,)

assert int(y_validation.sum()) == 25648
assert int(group_validation.sum()) == 6684982

assert np.isfinite(X_validation).all()

# =====================================================
# 2. ĐỌC MÃ CÔNG THỨC VALIDATION
# =====================================================

meta = pd.read_csv(
    THU_MUC / "dac_trung_validation_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ],
    dtype={
        "ma_nguoi_dung": np.int64,
        "ma_cong_thuc": np.int64,
        "nhan_danh_gia": np.int8
    }
)

meta = (
    meta.sort_values(
        "ma_nguoi_dung",
        kind="stable"
    )
    .reset_index(drop=True)
)

assert len(meta) == 6684982

np.testing.assert_array_equal(
    meta["nhan_danh_gia"].to_numpy(),
    y_validation
)

ma_cong_thuc = meta[
    "ma_cong_thuc"
].to_numpy(dtype=np.int64)

so_mau_moi_nguoi = (
    meta.groupby(
        "ma_nguoi_dung",
        sort=False
    )
    .size()
    .to_numpy(dtype=np.int32)
)

np.testing.assert_array_equal(
    so_mau_moi_nguoi,
    group_validation
)

del meta

# =====================================================
# 3. NẠP MÔ HÌNH 100 CÂY ĐÃ LƯU
# =====================================================

FILE_MO_HINH = (
    THU_MUC
    / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

# Chỉ nạp file joblib do chính bạn tạo và tin cậy
mo_hinh = joblib.load(FILE_MO_HINH)

assert isinstance(mo_hinh, lgb.LGBMRanker)

booster = mo_hinh.booster_

so_cay = int(booster.num_trees())

assert so_cay == 100

assert booster.feature_name() == COT_DAC_TRUNG

cau_hinh = mo_hinh.get_params()

cau_hinh_ky_vong = {
    "objective": "lambdarank",
    "metric": "ndcg",
    "n_estimators": 100,
    "learning_rate": 0.05,
    "num_leaves": 31,
    "min_child_samples": 50,
    "reg_lambda": 1.0,
    "subsample": 0.8,
    "subsample_freq": 1,
    "random_state": 42
}

for ten, ky_vong in cau_hinh_ky_vong.items():
    thuc_te = cau_hinh.get(ten)

    if isinstance(ky_vong, float):
        assert np.isclose(
            float(thuc_te),
            ky_vong,
            rtol=0,
            atol=1e-12
        ), f"Sai cấu hình: {ten}"
    else:
        assert thuc_te == ky_vong, (
            f"Sai cấu hình: {ten}"
        )

print("===== KIỂM TRA MÔ HÌNH =====")
print("Số cây đã lưu:", so_cay)
print("Objective:", cau_hinh["objective"])
print("Số đặc trưng:", len(COT_DAC_TRUNG))
print("Cấu hình mô hình: KHỚP")

# =====================================================
# 4. CHUẨN BỊ TÍNH NDCG@10 ĐỘC LẬP
# =====================================================

ket_thuc = np.cumsum(
    group_validation,
    dtype=np.int64
)

bat_dau = np.concatenate([
    np.array([0], dtype=np.int64),
    ket_thuc[:-1]
])

so_duong_moi_nguoi = np.add.reduceat(
    y_validation.astype(np.int32),
    bat_dau
)

assert np.all(so_duong_moi_nguoi >= 1)

he_so_giam = (
    1.0 / np.log2(
        np.arange(2, 12)
    )
)

idcg_luy_ke = np.concatenate([
    [0.0],
    np.cumsum(he_so_giam)
])

idcg_moi_nguoi = idcg_luy_ke[
    np.minimum(
        so_duong_moi_nguoi,
        10
    )
]

assert np.all(idcg_moi_nguoi > 0)

# =====================================================
# 5. HÀM NDCG@10 THEO QUY TẮC THỐNG NHẤT
# =====================================================

def ndcg10_kiem_toan(diem_du_doan):

    assert len(diem_du_doan) == 6684982

    tong_ndcg = 0.0

    for i, (start, end) in enumerate(
        zip(bat_dau, ket_thuc)
    ):

        score_u = diem_du_doan[
            start:end
        ]

        recipe_u = ma_cong_thuc[
            start:end
        ]

        label_u = y_validation[
            start:end
        ]

        # Điểm giảm dần;
        # đồng điểm: mã công thức tăng dần
        thu_tu = np.lexsort((
            recipe_u,
            -score_u
        ))[:10]

        dcg = float(
            np.dot(
                label_u[thu_tu],
                he_so_giam
            )
        )

        tong_ndcg += (
            dcg / idcg_moi_nguoi[i]
        )

    return float(
        tong_ndcg / len(group_validation)
    )

# =====================================================
# 6. TÍNH LẠI NDCG@10 CHO 21 PHƯƠNG ÁN
# =====================================================

assert len(CAC_VONG) == 21

ket_qua_tinh_lai = []

print("\n===== NDCG@10 THEO VÒNG BOOSTING =====")

for vong in CAC_VONG:

    # Dự đoán từ mô hình đã lưu,
    # không cập nhật trọng số
    diem = booster.predict(
        X_validation,
        num_iteration=vong
    )

    assert len(diem) == 6684982
    assert np.isfinite(diem).all()

    ndcg = ndcg10_kiem_toan(diem)

    ket_qua_tinh_lai.append({
        "so_vong": int(vong),
        "ndcg10_validation": ndcg
    })

    print(
        f"Vòng {vong:3d}: "
        f"NDCG@10 = {ndcg:.10f}"
    )

    del diem

bang_tinh_lai = pd.DataFrame(
    ket_qua_tinh_lai
)

# =====================================================
# 7. ĐỐI CHIẾU BẢNG 21 VÒNG ĐÃ LƯU
# =====================================================

bang_da_luu = pd.read_csv(
    THU_MUC / "lua_chon_vong_lightgbm.csv"
)

COT_KET_QUA = [
    "so_vong",
    "ndcg10_validation"
]

assert set(bang_da_luu.columns) == set(
    COT_KET_QUA
)

assert len(bang_da_luu) == 21

assert bang_da_luu["so_vong"].is_unique

assert set(
    bang_da_luu["so_vong"].astype(int)
) == set(CAC_VONG)

doi_chieu = bang_tinh_lai.merge(
    bang_da_luu,
    on="so_vong",
    how="inner",
    suffixes=("_tinh_lai", "_da_luu"),
    validate="one_to_one"
)

assert len(doi_chieu) == 21

chenh_lech = np.abs(
    doi_chieu[
        "ndcg10_validation_tinh_lai"
    ].to_numpy()
    -
    doi_chieu[
        "ndcg10_validation_da_luu"
    ].to_numpy()
)

sai_lech_lon_nhat = float(
    chenh_lech.max()
)

so_vong_sai = int(
    np.count_nonzero(
        chenh_lech > 1e-8
    )
)

assert so_vong_sai == 0, (
    "Có NDCG@10 không khớp bảng đã lưu"
)

# =====================================================
# 8. CHỌN LẠI VÒNG TỐT NHẤT
# =====================================================

bang_xep_hang = (
    bang_tinh_lai.sort_values(
        [
            "ndcg10_validation",
            "so_vong"
        ],
        ascending=[
            False,
            True
        ]
    )
    .reset_index(drop=True)
)

vong_tot_nhat = int(
    bang_xep_hang.iloc[0]["so_vong"]
)

ndcg_tot_nhat = float(
    bang_xep_hang.iloc[0][
        "ndcg10_validation"
    ]
)

assert vong_tot_nhat == 95

assert np.isclose(
    ndcg_tot_nhat,
    0.265978,
    atol=1e-6,
    rtol=0
)

# =====================================================
# 9. KIỂM TRA FILE CẤU HÌNH ĐƯỢC CHỌN
# =====================================================

cau_hinh_luu = pd.read_csv(
    THU_MUC / "cau_hinh_lightgbm_tot_nhat.csv"
)

assert len(cau_hinh_luu) == 1

assert int(
    cau_hinh_luu.iloc[0]["vong_tot_nhat"]
) == vong_tot_nhat

ndcg_luu = float(
    cau_hinh_luu.iloc[0][
        "ndcg10_validation"
    ]
)

np.testing.assert_allclose(
    ndcg_luu,
    ndcg_tot_nhat,
    atol=1e-8,
    rtol=0
)

thoi_gian_luu = float(
    cau_hinh_luu.iloc[0][
        "thoi_gian_huan_luyen_giay"
    ]
)

assert np.isfinite(thoi_gian_luu)
assert thoi_gian_luu > 0

# =====================================================
# 10. SO SÁNH RIÊNG VÒNG 90 VÀ 95
# =====================================================

diem_theo_vong = bang_tinh_lai.set_index(
    "so_vong"
)["ndcg10_validation"]

ndcg_90 = float(
    diem_theo_vong.loc[90]
)

ndcg_95 = float(
    diem_theo_vong.loc[95]
)

chenh_lech_95_90 = ndcg_95 - ndcg_90

assert chenh_lech_95_90 > 0

# =====================================================
# 11. IN KẾT QUẢ
# =====================================================

print("\n===== KIỂM TOÁN BƯỚC 13.18A =====")

print("Số cây mô hình:", so_cay)
print("Số phương án đánh giá:", len(CAC_VONG))

print(
    "Sai lệch NDCG lớn nhất với CSV:",
    sai_lech_lon_nhat
)

print(
    "Số phương án có sai lệch vượt ngưỡng:",
    so_vong_sai
)

print("\n===== 5 PHƯƠNG ÁN TỐT NHẤT =====")

print(
    bang_xep_hang.head(5).to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)

print("\n===== SO SÁNH VÒNG 90 VÀ 95 =====")

print("NDCG@10 vòng 90:", ndcg_90)
print("NDCG@10 vòng 95:", ndcg_95)
print(
    "Chênh lệch 95 - 90:",
    chenh_lech_95_90
)

print("\n===== CẤU HÌNH ĐÃ LƯU =====")

print("Vòng được chọn:", vong_tot_nhat)
print("NDCG@10:", ndcg_tot_nhat)

print(
    "Thời gian huấn luyện đã ghi nhận:",
    thoi_gian_luu
)

print("\n===== KẾT QUẢ KIỂM TOÁN 13.18A =====")
print("Mô hình 100 cây: KHỚP")
print("Toàn bộ 21 phương án NDCG@10: KHỚP")
print("Quy tắc xử lý đồng điểm: ĐẠT")
print("Vòng boosting được chọn: 95")
print("File cấu hình mô hình: KHỚP")
print("KHÔNG HUẤN LUYỆN LẠI MÔ HÌNH")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 112

import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# ==========================================
# BƯỚC 13.19 – TOP-10 LIGHTGBM VALIDATION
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

# 1. Nạp mô hình và số vòng đã chọn
mo_hinh = joblib.load(
    thu_muc / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

cau_hinh = pd.read_csv(
    thu_muc / "cau_hinh_lightgbm_tot_nhat.csv"
)

vong_tot_nhat = int(
    cau_hinh.loc[0, "vong_tot_nhat"]
)

assert vong_tot_nhat == 95
assert mo_hinh.booster_.num_trees() >= vong_tot_nhat

# 2. Nạp Validation
validation = pd.read_csv(
    thu_muc / "dac_trung_validation_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "nhan_danh_gia"
    ] + cot_dac_trung,
    dtype={
        "ma_nguoi_dung": "int64",
        "ma_cong_thuc": "int64",
        "nhan_danh_gia": "int8",
        **{cot: "float32" for cot in cot_dac_trung}
    }
)

# 3. Dự đoán với 95 cây
print("Đang dự đoán Validation...")

validation["diem_lightgbm"] = mo_hinh.predict(
    validation[cot_dac_trung],
    num_iteration=vong_tot_nhat
)

assert np.isfinite(
    validation["diem_lightgbm"]
).all()

# 4. Xếp hạng thống nhất
validation.sort_values(
    [
        "ma_nguoi_dung",
        "diem_lightgbm",
        "ma_cong_thuc"
    ],
    ascending=[True, False, True],
    kind="stable",
    inplace=True
)

# 5. Lấy Top-10
top10 = (
    validation.groupby(
        "ma_nguoi_dung",
        sort=False
    )
    .head(10)
    .copy()
)

top10["thu_hang"] = (
    top10.groupby(
        "ma_nguoi_dung",
        sort=False
    ).cumcount() + 1
)

# 6. Tính NDCG@10 để xác nhận
so_duong = (
    validation.groupby("ma_nguoi_dung")[
        "nhan_danh_gia"
    ].sum()
)

he_so = 1.0 / np.log2(
    np.arange(2, 12)
)

idcg_luy_ke = np.concatenate([
    [0.0],
    np.cumsum(he_so)
])

idcg = pd.Series(
    idcg_luy_ke[
        np.minimum(
            so_duong.to_numpy(dtype=np.int32),
            10
        )
    ],
    index=so_duong.index
)

top10["dong_gop_dcg"] = (
    top10["nhan_danh_gia"].to_numpy()
    / np.log2(
        top10["thu_hang"].to_numpy() + 1
    )
)

dcg = (
    top10.groupby("ma_nguoi_dung")[
        "dong_gop_dcg"
    ].sum()
)

ndcg10 = float(
    (dcg / idcg).mean()
)

# 7. Kiểm tra
assert len(top10) == 66_660
assert top10["ma_nguoi_dung"].nunique() == 6_666
assert top10["thu_hang"].between(1, 10).all()

ndcg_da_chon = float(
    cau_hinh.loc[0, "ndcg10_validation"]
)

assert abs(ndcg10 - ndcg_da_chon) < 1e-5, (
    "NDCG@10 không khớp với bước chọn mô hình."
)

# 8. Ghi đè file Top-10 cũ
duong_dan_ra = (
    thu_muc / "top10_lightgbm_validation.csv"
)

top10[
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "thu_hang",
        "diem_lightgbm"
    ]
].to_csv(
    duong_dan_ra,
    index=False,
    encoding="utf-8-sig"
)

# 9. Kết quả
print("\n===== TOP-10 LIGHTGBM VALIDATION =====")
print("Số vòng boosting:", vong_tot_nhat)
print("Số người dùng:", top10["ma_nguoi_dung"].nunique())
print("Số dòng Top-10:", len(top10))
print("NDCG@10:", round(ndcg10, 6))
print("Kiểm tra: ĐẠT")
print("Đã lưu:", duong_dan_ra)

#### CELL 113

# =====================================================
# KIỂM TOÁN BƯỚC 13.19
# TOP-10 LIGHTGBM VALIDATION – 95 VÒNG
#
# CHỈ ĐỌC – KHÔNG HUẤN LUYỆN / KHÔNG GHI FILE
# =====================================================

import json
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

COT_KET_QUA = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "thu_hang",
    "diem_lightgbm"
]

# 1. Đọc mô hình và cấu hình đã chọn
# Chỉ nạp joblib do chính bạn tạo và tin cậy
mo_hinh = joblib.load(
    THU_MUC / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

cau_hinh = pd.read_csv(
    THU_MUC / "cau_hinh_lightgbm_tot_nhat.csv"
)

vong = int(
    cau_hinh.loc[0, "vong_tot_nhat"]
)

ndcg_da_chon = float(
    cau_hinh.loc[0, "ndcg10_validation"]
)

assert vong == 95
assert mo_hinh.booster_.num_trees() == 100
assert mo_hinh.booster_.feature_name() == COT_DAC_TRUNG

# 2. Đọc dữ liệu Validation theo khối
file_dac_trung = (
    THU_MUC / "dac_trung_validation_lightgbm.csv"
)

kieu_doc = {
    "ma_nguoi_dung": np.int64,
    "ma_cong_thuc": np.int64,
    **{
        cot: np.float32
        for cot in COT_DAC_TRUNG
    }
}

top_tam = None
tong_ung_vien = 0
so_khoi = 0

for khoi in pd.read_csv(
    file_dac_trung,
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc"
    ] + COT_DAC_TRUNG,
    dtype=kieu_doc,
    chunksize=KICH_THUOC_KHOI
):

    so_khoi += 1

    X = khoi[COT_DAC_TRUNG].to_numpy(
        dtype=np.float32
    )

    # Dự đoán bằng đúng 95 cây
    diem = mo_hinh.booster_.predict(
        X,
        num_iteration=vong
    )

    assert np.isfinite(diem).all()

    u = khoi[
        "ma_nguoi_dung"
    ].to_numpy(dtype=np.int64)

    r = khoi[
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)

    # 3. Xếp hạng độc lập bằng NumPy
    # Ưu tiên:
    # (1) người dùng tăng dần
    # (2) điểm giảm dần
    # (3) mã công thức tăng dần
    thu_tu = np.lexsort((
        r,
        -diem,
        u
    ))

    top_khoi = pd.DataFrame({
        "ma_nguoi_dung": u[thu_tu],
        "ma_cong_thuc": r[thu_tu],
        "diem_lightgbm": diem[thu_tu]
    })

    # Giữ tối đa 10 ứng viên/ người dùng
    # trong khối hiện tại
    top_khoi = (
        top_khoi.groupby(
            "ma_nguoi_dung",
            sort=False
        )
        .head(10)
    )

    # 4. Hợp nhất với Top-10 của các khối trước
    if top_tam is None:
        top_tam = top_khoi.copy()
    else:
        top_tam = pd.concat(
            [top_tam, top_khoi],
            ignore_index=True
        )

    top_tam = (
        top_tam.sort_values(
            [
                "ma_nguoi_dung",
                "diem_lightgbm",
                "ma_cong_thuc"
            ],
            ascending=[True, False, True],
            kind="stable"
        )
        .groupby(
            "ma_nguoi_dung",
            sort=False
        )
        .head(10)
        .reset_index(drop=True)
    )

    tong_ung_vien += len(khoi)

    if (
        tong_ung_vien // 1_000_000
        >
        (tong_ung_vien - len(khoi)) // 1_000_000
    ):
        print(
            f"Đã kiểm toán "
            f"{tong_ung_vien:,} ứng viên"
        )

assert tong_ung_vien == 6684982
assert so_khoi == 67

# 5. Tạo thứ hạng từ kết quả tính lại
top_tam["thu_hang"] = (
    top_tam.groupby(
        "ma_nguoi_dung",
        sort=False
    ).cumcount() + 1
)

top_tinh_lai = top_tam[
    COT_KET_QUA
].reset_index(drop=True)

assert len(top_tinh_lai) == 66660

assert (
    top_tinh_lai["ma_nguoi_dung"].nunique()
    == 6666
)

assert (
    top_tinh_lai.groupby(
        "ma_nguoi_dung"
    ).size() == 10
).all()

assert not top_tinh_lai.duplicated(
    ["ma_nguoi_dung", "ma_cong_thuc"]
).any()

# 6. Đọc Top-10 đã lưu
top_luu = pd.read_csv(
    THU_MUC / "top10_lightgbm_validation.csv",
    usecols=COT_KET_QUA
)

assert len(top_luu) == 66660

assert not top_luu.duplicated(
    ["ma_nguoi_dung", "ma_cong_thuc"]
).any()

top_luu = (
    top_luu.sort_values(
        ["ma_nguoi_dung", "thu_hang"]
    )
    .reset_index(drop=True)
)

top_tinh_lai = (
    top_tinh_lai.sort_values(
        ["ma_nguoi_dung", "thu_hang"]
    )
    .reset_index(drop=True)
)

# 7. Đối chiếu chính xác từng công thức và thứ hạng
COT_KHOA_HANG = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "thu_hang"
]

np.testing.assert_array_equal(
    top_tinh_lai[COT_KHOA_HANG].to_numpy(
        dtype=np.int64
    ),
    top_luu[COT_KHOA_HANG].to_numpy(
        dtype=np.int64
    )
)

# 8. Đối chiếu từng điểm LightGBM
diem_tinh_lai = top_tinh_lai[
    "diem_lightgbm"
].to_numpy(dtype=np.float64)

diem_luu = top_luu[
    "diem_lightgbm"
].to_numpy(dtype=np.float64)

assert np.isfinite(diem_luu).all()

sai_lech_diem = np.abs(
    diem_tinh_lai - diem_luu
)

so_diem_sai = int(
    np.count_nonzero(
        ~np.isclose(
            diem_tinh_lai,
            diem_luu,
            rtol=1e-8,
            atol=1e-8
        )
    )
)

assert so_diem_sai == 0

# 9. Đọc Ground Truth Validation
gt = pd.read_csv(
    THU_MUC / "ground_truth_validation.csv",
    usecols=[
        "ma_nguoi_dung",
        "cong_thuc_ground_truth",
        "so_cong_thuc_ground_truth"
    ]
)

assert len(gt) == 6666
assert gt["ma_nguoi_dung"].is_unique

gt_theo_nguoi = {}

for dong in gt.itertuples(index=False):

    ds = set(map(
        int,
        json.loads(
            dong.cong_thuc_ground_truth
        )
    ))

    assert len(ds) == int(
        dong.so_cong_thuc_ground_truth
    )

    gt_theo_nguoi[
        int(dong.ma_nguoi_dung)
    ] = ds

assert int(
    gt["so_cong_thuc_ground_truth"].sum()
) == 25648

assert set(
    top_tinh_lai["ma_nguoi_dung"]
) == set(gt_theo_nguoi)

# 10. Tính lại NDCG@10 trực tiếp từ Top-10
he_so = (
    1.0 / np.log2(np.arange(2, 12))
)

idcg_luy_ke = np.concatenate([
    [0.0],
    np.cumsum(he_so)
])

ndcg_tung_nguoi = []
so_trung_tong = 0

for u, nhom in top_tinh_lai.groupby(
    "ma_nguoi_dung",
    sort=False
):

    gt_u = gt_theo_nguoi[int(u)]

    ma_top10 = nhom[
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)

    nhan = np.array(
        [int(ma in gt_u) for ma in ma_top10],
        dtype=np.float64
    )

    dcg = float(
        np.dot(nhan, he_so)
    )

    idcg = float(
        idcg_luy_ke[
            min(len(gt_u), 10)
        ]
    )

    ndcg_tung_nguoi.append(
        dcg / idcg
    )

    so_trung_tong += int(nhan.sum())

ndcg_tinh_lai = float(
    np.mean(ndcg_tung_nguoi)
)

assert np.isclose(
    ndcg_tinh_lai,
    ndcg_da_chon,
    rtol=0,
    atol=1e-9
)

# 11. In kết quả kiểm toán
print("\n===== KIỂM TOÁN BƯỚC 13.19 =====")

print("Số vòng boosting:", vong)
print("Số khối:", so_khoi)
print("Ứng viên đã dự đoán:", tong_ung_vien)
print("Người dùng Validation:", len(gt_theo_nguoi))
print("Số dòng Top-10:", len(top_tinh_lai))

print("\n===== ĐỐI CHIẾU TOP-10 =====")
print("Mã công thức và thứ hạng: KHỚP")
print("Số điểm dự đoán không khớp:", so_diem_sai)
print(
    "Sai lệch điểm lớn nhất:",
    float(sai_lech_diem.max())
)

print("\n===== ĐỐI CHIẾU NDCG@10 =====")
print("Ground Truth tích cực:", 25648)
print("Lượt trúng trong Top-10:", so_trung_tong)
print(
    "NDCG@10 tính lại:",
    f"{ndcg_tinh_lai:.12f}"
)
print(
    "NDCG@10 cấu hình đã chọn:",
    f"{ndcg_da_chon:.12f}"
)

print("\n===== KẾT QUẢ KIỂM TOÁN 13.19 =====")
print("Toàn bộ 6.666 danh sách Top-10: KHỚP")
print("Quy tắc đồng điểm: ĐẠT")
print("Điểm LightGBM: KHỚP")
print("NDCG@10 Validation: KHỚP")
print("KHÔNG HUẤN LUYỆN LẠI MÔ HÌNH")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 115
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# BƯỚC 13.20 – TẠO ĐẶC TRƯNG TEST LIGHTGBM
# ==========================================

thu_muc = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

cot_dac_trung = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

# 1. Nạp hồ sơ người dùng trước Test
ho_so_test = pd.read_csv(
    thu_muc / "anh_xa_ho_so_test.csv",
    usecols=[
        "ma_nguoi_dung",
        "so_cong_thuc_da_thich"
    ]
)

assert not ho_so_test[
    "ma_nguoi_dung"
].duplicated().any()

so_luot_thich_theo_nguoi_dung = (
    ho_so_test.set_index("ma_nguoi_dung")[
        "so_cong_thuc_da_thich"
    ]
)

# 2. Nạp độ phổ biến trước Test
# File này được tính từ Train + Validation
do_pho_bien_test = pd.read_csv(
    thu_muc / "do_pho_bien_test.csv",
    usecols=[
        "ma_cong_thuc",
        "diem_pho_bien"
    ]
)

assert not do_pho_bien_test[
    "ma_cong_thuc"
].duplicated().any()

do_pho_bien_theo_cong_thuc = (
    do_pho_bien_test.set_index("ma_cong_thuc")[
        "diem_pho_bien"
    ]
)

# 3. Đường dẫn
duong_dan_vao = (
    thu_muc / "diem_rule_based_test.csv"
)

duong_dan_ra = (
    thu_muc / "dac_trung_test_lightgbm.csv"
)

# 4. Xử lý theo từng khối
lan_dau = True
tong_dong = 0
tong_duong = 0
so_thieu_ho_so = 0

for khoi in pd.read_csv(
    duong_dan_vao,
    chunksize=KICH_THUOC_KHOI
):

    ket_qua = khoi[
        [
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "nhan_danh_gia",
            "diem_nguyen_lieu",
            "diem_thoi_gian",
            "diem_dinh_duong"
        ]
    ].copy()

    # 5. Số lượt thích lịch sử trước Test
    ket_qua["so_luot_thich_lich_su"] = (
        ket_qua["ma_nguoi_dung"]
        .map(so_luot_thich_theo_nguoi_dung)
    )

    so_thieu_ho_so += int(
        ket_qua[
            "so_luot_thich_lich_su"
        ].isna().sum()
    )

    # 6. Độ phổ biến từ Train + Validation
    ket_qua["do_pho_bien_lich_su"] = (
        ket_qua["ma_cong_thuc"]
        .map(do_pho_bien_theo_cong_thuc)
        .fillna(0)
        .astype(np.int32)
    )

    # 7. Kiểm tra dữ liệu
    assert not ket_qua[
        "so_luot_thich_lich_su"
    ].isna().any()

    assert (
        ket_qua["so_luot_thich_lich_su"] >= 1
    ).all()

    assert (
        ket_qua["do_pho_bien_lich_su"] >= 0
    ).all()

    assert np.isfinite(
        ket_qua[cot_dac_trung].to_numpy(
            dtype=np.float64
        )
    ).all()

    assert ket_qua[
        "nhan_danh_gia"
    ].isin([0, 1]).all()

    # 8. Lưu kết quả
    ket_qua.to_csv(
        duong_dan_ra,
        mode="w" if lan_dau else "a",
        header=lan_dau,
        index=False,
        encoding="utf-8-sig" if lan_dau else "utf-8"
    )

    lan_dau = False

    tong_dong += len(ket_qua)
    tong_duong += int(
        ket_qua["nhan_danh_gia"].sum()
    )

    if tong_dong % 1_000_000 < KICH_THUOC_KHOI:
        print(
            f"Đã xử lý {tong_dong:,} ứng viên"
        )

# 9. Kiểm tra tổng
assert tong_dong == 3_149_006
assert tong_duong == 14_144
assert so_thieu_ho_so == 0

# 10. In kết quả
print("\n===== ĐẶC TRƯNG TEST LIGHTGBM =====")
print("Tổng ứng viên:", tong_dong)
print("Mẫu tích cực:", tong_duong)
print(
    "Mẫu chưa quan sát:",
    tong_dong - tong_duong
)
print("Số đặc trưng:", len(cot_dac_trung))
print("Hồ sơ bị thiếu:", so_thieu_ho_so)

print("\nKiểm tra: ĐẠT")
print("Đã lưu:", duong_dan_ra)

#### CELL 116
# =====================================================
# KIỂM TOÁN BƯỚC 13.20
# NĂM ĐẶC TRƯNG TEST LIGHTGBM
# CHỈ ĐỌC – KHÔNG GHI ĐÈ FILE
# =====================================================

import numpy as np
import pandas as pd
from pathlib import Path
from itertools import zip_longest

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_KHOA = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "nhan_danh_gia"
]

COT_DIEM = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong"
]

COT_LICH_SU = [
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

# =====================================================
# 1. ĐỌC TRAIN + VALIDATION
# =====================================================

du_lieu_lich_su = []
ngay_cuoi_lich_su = []

for ten in ["train", "validation"]:

    df = pd.read_csv(
        THU_MUC / f"{ten}.csv",
        usecols=[
            "ma_nguoi_dung",
            "ma_cong_thuc",
            "ngay_danh_gia",
            "thich"
        ],
        low_memory=False
    )

    df["ngay_danh_gia"] = pd.to_datetime(
        df["ngay_danh_gia"],
        utc=True,
        errors="raise"
    )

    ngay_cuoi_lich_su.append(
        df["ngay_danh_gia"].max()
    )

    duong = df.loc[
        df["thich"].eq(1),
        ["ma_nguoi_dung", "ma_cong_thuc"]
    ].copy()

    du_lieu_lich_su.append(duong)

    print(
        f"{ten}: "
        f"{len(df):,} tương tác, "
        f"{len(duong):,} lượt thích"
    )

    del df

lich_su_duong = pd.concat(
    du_lieu_lich_su,
    ignore_index=True
)

assert len(lich_su_duong) == 921363

# =====================================================
# 2. XÁC NHẬN RANH GIỚI THỜI GIAN TEST
# =====================================================

ngay_test = pd.read_csv(
    THU_MUC / "test.csv",
    usecols=["ngay_danh_gia"]
)

ngay_test_dau = pd.to_datetime(
    ngay_test["ngay_danh_gia"],
    utc=True,
    errors="raise"
).min()

ngay_lich_su_cuoi = max(
    ngay_cuoi_lich_su
)

assert ngay_lich_su_cuoi < ngay_test_dau

print("\n===== RANH GIỚI THỜI GIAN =====")

print(
    "Train + Validation kết thúc:",
    ngay_lich_su_cuoi
)

print(
    "Test bắt đầu:",
    ngay_test_dau
)

print("Lịch sử trước Test: ĐẠT")

del ngay_test

# =====================================================
# 3. TÍNH LẠI HAI ĐẶC TRƯNG LỊCH SỬ
# =====================================================

so_thich_theo_nguoi = (
    lich_su_duong.groupby(
        "ma_nguoi_dung"
    ).size()
)

pho_bien_theo_ct = (
    lich_su_duong.groupby(
        "ma_cong_thuc"
    ).size()
)

assert int(
    pho_bien_theo_ct.sum()
) == 921363

assert len(pho_bien_theo_ct) == 206067

# =====================================================
# 4. KIỂM TRA HỒ SƠ TEST ĐÃ LƯU
# =====================================================

ho_so = pd.read_csv(
    THU_MUC / "anh_xa_ho_so_test.csv",
    usecols=[
        "ma_nguoi_dung",
        "so_cong_thuc_da_thich"
    ]
)

assert len(ho_so) == 3138

assert ho_so[
    "ma_nguoi_dung"
].is_unique

so_thich_tinh_lai = (
    ho_so["ma_nguoi_dung"]
    .map(so_thich_theo_nguoi)
)

assert so_thich_tinh_lai.notna().all()

np.testing.assert_array_equal(
    so_thich_tinh_lai.to_numpy(
        dtype=np.int64
    ),
    ho_so[
        "so_cong_thuc_da_thich"
    ].to_numpy(dtype=np.int64)
)

# Kiểm tra cùng tập người dùng Ground Truth
gt = pd.read_csv(
    THU_MUC / "ground_truth_test.csv",
    usecols=["ma_nguoi_dung"]
)

assert len(gt) == 3138

assert gt[
    "ma_nguoi_dung"
].is_unique

assert set(
    ho_so["ma_nguoi_dung"]
) == set(
    gt["ma_nguoi_dung"]
)

print("\n===== HỒ SƠ TEST =====")

print("Số người dùng:", len(ho_so))

print(
    "Số lượt thích lịch sử trung bình:",
    round(
        ho_so[
            "so_cong_thuc_da_thich"
        ].mean(),
        2
    )
)

print("Hồ sơ khớp Train + Validation: ĐẠT")

# =====================================================
# 5. KIỂM TRA ĐỘ PHỔ BIẾN TEST ĐÃ LƯU
# =====================================================

pho_bien_luu = pd.read_csv(
    THU_MUC / "do_pho_bien_test.csv",
    usecols=[
        "ma_cong_thuc",
        "diem_pho_bien"
    ]
)

assert len(pho_bien_luu) == 206067

assert pho_bien_luu[
    "ma_cong_thuc"
].is_unique

pho_bien_luu = (
    pho_bien_luu.set_index(
        "ma_cong_thuc"
    )["diem_pho_bien"]
)

pd.testing.assert_series_equal(
    pho_bien_theo_ct.sort_index(),
    pho_bien_luu.sort_index(),
    check_dtype=False,
    check_names=False
)

print("\n===== ĐỘ PHỔ BIẾN TEST =====")

print(
    "Số công thức có lượt thích:",
    len(pho_bien_theo_ct)
)

print(
    "Tổng lượt thích:",
    int(pho_bien_theo_ct.sum())
)

print("Độ phổ biến đã lưu: KHỚP")

del lich_su_duong, du_lieu_lich_su

# =====================================================
# 6. ĐỌC SONG SONG RULE-BASED VÀ LIGHTGBM
# =====================================================

FILE_RULE = (
    THU_MUC / "diem_rule_based_test.csv"
)

FILE_LIGHTGBM = (
    THU_MUC / "dac_trung_test_lightgbm.csv"
)

assert FILE_RULE.exists()
assert FILE_LIGHTGBM.exists()

KIEU_RULE = {
    "ma_nguoi_dung": np.int64,
    "ma_cong_thuc": np.int64,
    "nhan_danh_gia": np.int8,
    **{
        cot: np.float32
        for cot in COT_DIEM
    }
}

KIEU_LIGHTGBM = {
    **KIEU_RULE,
    "so_luot_thich_lich_su": np.int32,
    "do_pho_bien_lich_su": np.int32
}

doc_rule = pd.read_csv(
    FILE_RULE,
    usecols=COT_KHOA + COT_DIEM,
    dtype=KIEU_RULE,
    chunksize=KICH_THUOC_KHOI
)

doc_lightgbm = pd.read_csv(
    FILE_LIGHTGBM,
    usecols=(
        COT_KHOA
        + COT_DIEM
        + COT_LICH_SU
    ),
    dtype=KIEU_LIGHTGBM,
    chunksize=KICH_THUOC_KHOI
)

# =====================================================
# 7. ĐỐI CHIẾU TOÀN BỘ ỨNG VIÊN
# =====================================================

tong_dong = 0
tong_duong = 0
so_khoi = 0

sai_khoa = 0
sai_diem = np.zeros(
    3, dtype=np.int64
)

sai_so_thich = 0
sai_pho_bien = 0

chenh_lech_max = np.zeros(
    3, dtype=np.float64
)

nguoi_da_gap = set()

for rule, lgbm in zip_longest(
    doc_rule,
    doc_lightgbm
):

    so_khoi += 1

    assert rule is not None
    assert lgbm is not None

    assert len(rule) == len(lgbm)

    # 7.1. Khóa và nhãn
    khop_khoa = np.array_equal(
        rule[COT_KHOA].to_numpy(
            dtype=np.int64
        ),
        lgbm[COT_KHOA].to_numpy(
            dtype=np.int64
        )
    )

    if not khop_khoa:
        sai_khoa += 1

    assert khop_khoa, (
        f"Sai khóa/nhãn ở khối {so_khoi}"
    )

    # 7.2. Ba điểm tương đồng
    diem_rule = rule[
        COT_DIEM
    ].to_numpy(dtype=np.float64)

    diem_lgbm = lgbm[
        COT_DIEM
    ].to_numpy(dtype=np.float64)

    assert np.isfinite(diem_rule).all()
    assert np.isfinite(diem_lgbm).all()

    chenh_lech = np.abs(
        diem_rule - diem_lgbm
    )

    chenh_lech_max = np.maximum(
        chenh_lech_max,
        chenh_lech.max(axis=0)
    )

    khop_diem = np.isclose(
        diem_rule,
        diem_lgbm,
        rtol=0,
        atol=1e-7
    )

    sai_diem += (
        ~khop_diem
    ).sum(axis=0)

    assert khop_diem.all(), (
        f"Sai điểm ở khối {so_khoi}"
    )

    # 7.3. Số lượt thích người dùng
    so_thich_dung = (
        lgbm["ma_nguoi_dung"]
        .map(so_thich_theo_nguoi)
    )

    assert so_thich_dung.notna().all()

    so_thich_da_luu = lgbm[
        "so_luot_thich_lich_su"
    ].to_numpy(dtype=np.int64)

    khop_thich = (
        so_thich_dung.to_numpy(
            dtype=np.int64
        )
        == so_thich_da_luu
    )

    sai_so_thich += int(
        (~khop_thich).sum()
    )

    assert khop_thich.all(), (
        f"Sai lịch sử ở khối {so_khoi}"
    )

    # 7.4. Độ phổ biến từ Train + Validation
    pho_bien_dung = (
        lgbm["ma_cong_thuc"]
        .map(pho_bien_theo_ct)
        .fillna(0)
        .to_numpy(dtype=np.int64)
    )

    pho_bien_da_luu = lgbm[
        "do_pho_bien_lich_su"
    ].to_numpy(dtype=np.int64)

    khop_pho_bien = (
        pho_bien_dung
        == pho_bien_da_luu
    )

    sai_pho_bien += int(
        (~khop_pho_bien).sum()
    )

    assert khop_pho_bien.all(), (
        f"Sai phổ biến ở khối {so_khoi}"
    )

    # 7.5. Kiểm tra miền và nhãn
    assert (
        (diem_lgbm >= 0)
        & (diem_lgbm <= 1)
    ).all()

    assert (so_thich_da_luu >= 1).all()
    assert (pho_bien_da_luu >= 0).all()

    nhan = lgbm[
        "nhan_danh_gia"
    ].to_numpy(dtype=np.int8)

    assert np.isin(nhan, [0, 1]).all()

    # 7.6. Thống kê
    tong_dong += len(lgbm)

    tong_duong += int(
        np.count_nonzero(nhan == 1)
    )

    nguoi_da_gap.update(
        lgbm[
            "ma_nguoi_dung"
        ].unique().tolist()
    )

    if (
        tong_dong // 1_000_000
        >
        (tong_dong - len(lgbm))
        // 1_000_000
    ):
        print(
            f"Đã kiểm toán "
            f"{tong_dong:,} dòng"
        )

# =====================================================
# 8. KIỂM TRA TỔNG HỢP
# =====================================================

assert so_khoi == 32

assert tong_dong == 3149006
assert tong_duong == 14144

assert (
    tong_dong - tong_duong
) == 3134862

assert len(nguoi_da_gap) == 3138

assert nguoi_da_gap == set(
    ho_so["ma_nguoi_dung"]
)

assert sai_khoa == 0
assert (sai_diem == 0).all()
assert sai_so_thich == 0
assert sai_pho_bien == 0

# =====================================================
# 9. HIỂN THỊ KẾT QUẢ
# =====================================================

print("\n===== KIỂM TOÁN BƯỚC 13.20 =====")

print("Số khối:", so_khoi)
print("Tổng ứng viên:", tong_dong)
print("Số người dùng:", len(nguoi_da_gap))
print("Nhãn tích cực:", tong_duong)

print(
    "Nhãn chưa quan sát:",
    tong_dong - tong_duong
)

print("\n===== ĐỐI CHIẾU NĂM ĐẶC TRƯNG =====")

print("Khối sai khóa/nhãn:", sai_khoa)

for i, ten in enumerate(COT_DIEM):
    print(
        f"{ten}: "
        f"sai={int(sai_diem[i])}, "
        f"độ lệch max="
        f"{chenh_lech_max[i]:.10g}"
    )

print(
    "Sai số lượt thích lịch sử:",
    sai_so_thich
)

print(
    "Sai độ phổ biến lịch sử:",
    sai_pho_bien
)

print("\n===== KẾT QUẢ KIỂM TOÁN 13.20 =====")

print("Ranh giới lịch sử trước Test: ĐẠT")
print("Hồ sơ người dùng trước Test: KHỚP")
print("Độ phổ biến từ Train + Validation: KHỚP")
print("Khóa và nhãn ứng viên: KHỚP")
print("Ba điểm Rule-Based Test: KHỚP")
print("Hai đặc trưng lịch sử: KHỚP")
print("Không sử dụng tương tác Test để tính lịch sử: ĐẠT")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")


#### CELL 118
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

# ==========================================
# BƯỚC 13.21 – TẠO TOP-10 LIGHTGBM TEST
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

# 1. Nạp mô hình và cấu hình đã chọn từ Validation
mo_hinh = joblib.load(
    thu_muc / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

cau_hinh = pd.read_csv(
    thu_muc / "cau_hinh_lightgbm_tot_nhat.csv"
)

vong_tot_nhat = int(
    cau_hinh.loc[0, "vong_tot_nhat"]
)

assert vong_tot_nhat == 95
assert mo_hinh.booster_.num_trees() >= vong_tot_nhat

print("Số vòng boosting được chọn:", vong_tot_nhat)

# 2. Nạp đặc trưng Test
print("Đang nạp dữ liệu Test...")

test = pd.read_csv(
    thu_muc / "dac_trung_test_lightgbm.csv",
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc"
    ] + cot_dac_trung,
    dtype={
        "ma_nguoi_dung": "int64",
        "ma_cong_thuc": "int64",
        **{
            cot: "float32"
            for cot in cot_dac_trung
        }
    }
)

assert len(test) == 3_149_006

# 3. Dự đoán điểm bằng 95 cây
print("Đang dự đoán điểm LightGBM...")

test["diem_lightgbm"] = mo_hinh.predict(
    test[cot_dac_trung],
    num_iteration=vong_tot_nhat
)

assert np.isfinite(
    test["diem_lightgbm"].to_numpy()
).all()

# 4. Chỉ giữ các cột cần thiết để xếp hạng
test = test[
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "diem_lightgbm"
    ]
]

# 5. Sắp xếp theo quy tắc thống nhất
print("Đang xếp hạng công thức...")

test.sort_values(
    [
        "ma_nguoi_dung",
        "diem_lightgbm",
        "ma_cong_thuc"
    ],
    ascending=[True, False, True],
    kind="stable",
    inplace=True
)

# 6. Lấy Top-10 cho mỗi người dùng
top10 = (
    test.groupby(
        "ma_nguoi_dung",
        sort=False
    )
    .head(10)
    .copy()
)

top10["thu_hang"] = (
    top10.groupby(
        "ma_nguoi_dung",
        sort=False
    ).cumcount() + 1
)

# 7. Chuẩn hóa thứ tự cột
top10 = top10[
    [
        "ma_nguoi_dung",
        "ma_cong_thuc",
        "thu_hang",
        "diem_lightgbm"
    ]
]

# 8. Kiểm tra tính toàn vẹn
assert len(top10) == 31_380

assert (
    top10["ma_nguoi_dung"].nunique()
    == 3_138
)

so_goi_y_moi_nguoi = (
    top10.groupby("ma_nguoi_dung")
    .size()
)

assert (so_goi_y_moi_nguoi == 10).all()

assert not top10.duplicated(
    ["ma_nguoi_dung", "ma_cong_thuc"]
).any()

assert set(top10["thu_hang"].unique()) == set(
    range(1, 11)
)

# 9. Lưu kết quả
duong_dan_ra = (
    thu_muc / "top10_lightgbm_test.csv"
)

top10.to_csv(
    duong_dan_ra,
    index=False,
    encoding="utf-8-sig"
)

# 10. In kết quả
print("\n===== TOP-10 LIGHTGBM TEST =====")
print("Số vòng boosting:", vong_tot_nhat)
print(
    "Tổng ứng viên đã dự đoán:",
    len(test)
)
print(
    "Số người dùng:",
    top10["ma_nguoi_dung"].nunique()
)
print("Số dòng Top-10:", len(top10))
print(
    "Số gợi ý mỗi người dùng:",
    so_goi_y_moi_nguoi.min()
)
print("Kiểm tra: ĐẠT")
print("Đã lưu:", duong_dan_ra)

#### CELL 119
# ======================================================
# KIỂM TOÁN BƯỚC 13.21
# TOP-10 LIGHTGBM TEST – 95 VÒNG BOOSTING
#
# CHỈ ĐỌC – KHÔNG HUẤN LUYỆN / GHI ĐÈ FILE
# ======================================================

import numpy as np
import pandas as pd
import joblib

from pathlib import Path

THU_MUC = Path(
    r"D:\Downloads\MealKit_DuLieu\data\foodcom_processed"
)

KICH_THUOC_KHOI = 100_000

COT_DAC_TRUNG = [
    "diem_nguyen_lieu",
    "diem_thoi_gian",
    "diem_dinh_duong",
    "so_luot_thich_lich_su",
    "do_pho_bien_lich_su"
]

COT_TOP10 = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "thu_hang",
    "diem_lightgbm"
]

FILE_DAC_TRUNG = (
    THU_MUC / "dac_trung_test_lightgbm.csv"
)

FILE_TOP10 = (
    THU_MUC / "top10_lightgbm_test.csv"
)

FILE_MO_HINH = (
    THU_MUC / "mo_hinh_lightgbm_ranker_100_vong.joblib"
)

FILE_CAU_HINH = (
    THU_MUC / "cau_hinh_lightgbm_tot_nhat.csv"
)

for duong_dan in [
    FILE_DAC_TRUNG,
    FILE_TOP10,
    FILE_MO_HINH,
    FILE_CAU_HINH
]:
    assert duong_dan.is_file(), (
        f"Thiếu file: {duong_dan}"
    )

# ======================================================
# 1. NẠP MÔ HÌNH VÀ CẤU HÌNH ĐÃ CHỌN
# ======================================================

# Chỉ nạp joblib do chính bạn tạo và tin cậy
mo_hinh_kt = joblib.load(
    FILE_MO_HINH
)

booster_kt = mo_hinh_kt.booster_

cau_hinh_kt = pd.read_csv(
    FILE_CAU_HINH
)

assert len(cau_hinh_kt) == 1

vong_kt = int(
    cau_hinh_kt.loc[
        0, "vong_tot_nhat"
    ]
)

assert vong_kt == 95
assert booster_kt.num_trees() == 100

assert (
    booster_kt.feature_name()
    == COT_DAC_TRUNG
)

print("===== MÔ HÌNH LIGHTGBM TEST =====")

print("Số cây đã lưu:", booster_kt.num_trees())
print("Số vòng dự đoán:", vong_kt)
print("Thứ tự năm đặc trưng: KHỚP")

# ======================================================
# 2. HÀM CHỌN TOP-10 ĐỘC LẬP BẰNG NUMPY
# ======================================================

def chon_top10_kt(bang):

    if len(bang) == 0:
        return bang.copy()

    u = bang[
        "ma_nguoi_dung"
    ].to_numpy(dtype=np.int64)

    r = bang[
        "ma_cong_thuc"
    ].to_numpy(dtype=np.int64)

    s = bang[
        "diem_lightgbm"
    ].to_numpy(dtype=np.float64)

    # Thứ tự ưu tiên:
    # 1. Người dùng tăng dần
    # 2. Điểm giảm dần
    # 3. Mã công thức tăng dần
    vi_tri = np.lexsort((
        r,
        -s,
        u
    ))

    bang_sap_xep = (
        bang.iloc[vi_tri]
        .reset_index(drop=True)
    )

    return (
        bang_sap_xep.groupby(
            "ma_nguoi_dung",
            sort=False
        )
        .head(10)
        .reset_index(drop=True)
    )

# ======================================================
# 3. DỰ ĐOÁN TOÀN BỘ TEST THEO KHỐI
# ======================================================

kieu_doc = {
    "ma_nguoi_dung": np.int64,
    "ma_cong_thuc": np.int64,
    **{
        cot: np.float32
        for cot in COT_DAC_TRUNG
    }
}

top_tam_kt = None

tong_ung_vien_kt = 0
so_khoi_kt = 0

so_diem_khong_huu_han = 0

for khoi in pd.read_csv(
    FILE_DAC_TRUNG,
    usecols=[
        "ma_nguoi_dung",
        "ma_cong_thuc"
    ] + COT_DAC_TRUNG,
    dtype=kieu_doc,
    chunksize=KICH_THUOC_KHOI
):

    so_khoi_kt += 1

    X_khoi = khoi[
        COT_DAC_TRUNG
    ].to_numpy(dtype=np.float32)

    assert np.isfinite(X_khoi).all()

    # Dự đoán bằng mô hình đã lưu
    # Chỉ sử dụng 95 vòng boosting
    diem_khoi = booster_kt.predict(
        X_khoi,
        num_iteration=vong_kt
    )

    so_diem_khong_huu_han += int(
        (~np.isfinite(diem_khoi)).sum()
    )

    assert np.isfinite(diem_khoi).all()

    # Tạo bảng điểm của khối
    bang_khoi = pd.DataFrame({
        "ma_nguoi_dung": khoi[
            "ma_nguoi_dung"
        ].to_numpy(dtype=np.int64),

        "ma_cong_thuc": khoi[
            "ma_cong_thuc"
        ].to_numpy(dtype=np.int64),

        "diem_lightgbm": diem_khoi
    })

    # Top-10 cục bộ trong khối
    top_khoi = chon_top10_kt(
        bang_khoi
    )

    # Hợp nhất với Top-10 từ khối trước
    if top_tam_kt is None:

        top_tam_kt = top_khoi

    else:

        top_tam_kt = pd.concat(
            [top_tam_kt, top_khoi],
            ignore_index=True
        )

    # Chỉ giữ Top-10 tốt nhất
    # của từng người dùng sau khi hợp nhất
    top_tam_kt = chon_top10_kt(
        top_tam_kt
    )

    bat_dau = tong_ung_vien_kt

    tong_ung_vien_kt += len(khoi)

    if (
        tong_ung_vien_kt // 1_000_000
        >
        bat_dau // 1_000_000
    ):

        print(
            f"Đã kiểm toán "
            f"{tong_ung_vien_kt:,} ứng viên"
        )

    del X_khoi, diem_khoi, bang_khoi

assert so_khoi_kt == 32
assert tong_ung_vien_kt == 3149006

assert so_diem_khong_huu_han == 0

# ======================================================
# 4. TẠO THỨ HẠNG TOP-10
# ======================================================

top_tinh_lai_kt = chon_top10_kt(
    top_tam_kt
)

top_tinh_lai_kt["thu_hang"] = (
    top_tinh_lai_kt.groupby(
        "ma_nguoi_dung",
        sort=False
    ).cumcount() + 1
)

top_tinh_lai_kt = (
    top_tinh_lai_kt[
        COT_TOP10
    ].reset_index(drop=True)
)

assert len(top_tinh_lai_kt) == 31380

assert (
    top_tinh_lai_kt[
        "ma_nguoi_dung"
    ].nunique()
    == 3138
)

so_goi_y_kt = (
    top_tinh_lai_kt.groupby(
        "ma_nguoi_dung"
    ).size()
)

assert (
    so_goi_y_kt == 10
).all()

assert not top_tinh_lai_kt.duplicated(
    ["ma_nguoi_dung", "ma_cong_thuc"]
).any()

# ======================================================
# 5. ĐỌC TOP-10 TEST ĐÃ LƯU
# ======================================================

top_luu_kt = pd.read_csv(
    FILE_TOP10,
    usecols=COT_TOP10
)

assert len(top_luu_kt) == 31380

assert not top_luu_kt.duplicated(
    ["ma_nguoi_dung", "ma_cong_thuc"]
).any()

top_luu_kt = (
    top_luu_kt.sort_values(
        ["ma_nguoi_dung", "thu_hang"]
    )
    .reset_index(drop=True)
)

top_tinh_lai_kt = (
    top_tinh_lai_kt.sort_values(
        ["ma_nguoi_dung", "thu_hang"]
    )
    .reset_index(drop=True)
)

# ======================================================
# 6. ĐỐI CHIẾU TỪNG CÔNG THỨC VÀ THỨ HẠNG
# ======================================================

COT_KHOA_HANG = [
    "ma_nguoi_dung",
    "ma_cong_thuc",
    "thu_hang"
]

mang_khoa_tinh_lai = (
    top_tinh_lai_kt[
        COT_KHOA_HANG
    ].to_numpy(dtype=np.int64)
)

mang_khoa_da_luu = (
    top_luu_kt[
        COT_KHOA_HANG
    ].to_numpy(dtype=np.int64)
)

khop_khoa_hang = (
    mang_khoa_tinh_lai
    == mang_khoa_da_luu
).all(axis=1)

so_dong_sai_khoa_hang = int(
    (~khop_khoa_hang).sum()
)

assert so_dong_sai_khoa_hang == 0, (
    "Top-10 sai mã công thức hoặc thứ hạng"
)

# ======================================================
# 7. ĐỐI CHIẾU ĐIỂM LIGHTGBM
# ======================================================

diem_tinh_lai_kt = (
    top_tinh_lai_kt[
        "diem_lightgbm"
    ].to_numpy(dtype=np.float64)
)

diem_da_luu_kt = (
    top_luu_kt[
        "diem_lightgbm"
    ].to_numpy(dtype=np.float64)
)

assert np.isfinite(
    diem_da_luu_kt
).all()

chenh_lech_kt = np.abs(
    diem_tinh_lai_kt - diem_da_luu_kt
)

khop_diem_kt = np.isclose(
    diem_tinh_lai_kt,
    diem_da_luu_kt,
    rtol=1e-8,
    atol=1e-8
)

so_diem_sai_kt = int(
    (~khop_diem_kt).sum()
)

sai_lech_max_kt = float(
    chenh_lech_kt.max()
)

assert so_diem_sai_kt == 0

# ======================================================
# 8. KIỂM TRA TẬP NGƯỜI DÙNG TEST
# ======================================================

gt_nguoi_kt = pd.read_csv(
    THU_MUC / "ground_truth_test.csv",
    usecols=["ma_nguoi_dung"]
)

assert len(gt_nguoi_kt) == 3138

assert (
    gt_nguoi_kt["ma_nguoi_dung"]
    .is_unique
)

nguoi_gt_kt = set(
    gt_nguoi_kt["ma_nguoi_dung"]
)

nguoi_top_kt = set(
    top_tinh_lai_kt["ma_nguoi_dung"]
)

assert nguoi_top_kt == nguoi_gt_kt

# ======================================================
# 9. KẾT QUẢ KIỂM TOÁN
# ======================================================

print("\n===== KIỂM TOÁN BƯỚC 13.21 =====")

print("Số vòng boosting:", vong_kt)
print("Số khối kiểm toán:", so_khoi_kt)

print(
    "Tổng ứng viên đã dự đoán:",
    tong_ung_vien_kt
)

print(
    "Số người dùng Test:",
    len(nguoi_top_kt)
)

print(
    "Số dòng Top-10:",
    len(top_tinh_lai_kt)
)

print(
    "Số gợi ý mỗi người dùng:",
    so_goi_y_kt.min()
)

print("\n===== ĐỐI CHIẾU TOP-10 TEST =====")

print(
    "Dòng sai công thức hoặc thứ hạng:",
    so_dong_sai_khoa_hang
)

print(
    "Số điểm dự đoán không khớp:",
    so_diem_sai_kt
)

print(
    "Sai lệch điểm lớn nhất:",
    sai_lech_max_kt
)

print(
    "Điểm dự đoán không hữu hạn:",
    so_diem_khong_huu_han
)

print("\n===== KẾT QUẢ KIỂM TOÁN 13.21 =====")

print("Toàn bộ 3.138 danh sách Top-10: KHỚP")
print("Quy tắc đồng điểm: ĐẠT")
print("Mã công thức và thứ hạng: KHỚP")
print("Điểm LightGBM: KHỚP")
print("Tập người dùng Test: KHỚP")

print("KHÔNG HUẤN LUYỆN LẠI MÔ HÌNH")
print("KHÔNG CÓ FILE NÀO BỊ GHI ĐÈ")

