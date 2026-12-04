# Gợi ý Meal-kit trên Food.com: Rule-based so với Machine Learning (phiên bản 2.0)

Dự án NCKH đánh giá các phương pháp gợi ý công thức Meal-kit cá nhân hóa trên dữ liệu Food.com
(Most Popular, Content-Based TF-IDF, BPR-MF, ALS, LightGBM LambdaRank) theo giao thức thời gian chặt chẽ.

> **Giới hạn quan trọng.** Food.com là dữ liệu *đánh giá công thức nấu ăn*, không phải dữ liệu giao dịch Meal-kit.
> Kết quả cho biết các phương pháp xếp hạng hoạt động ra sao trên phản hồi công thức, không suy ra trực tiếp
> hiệu quả bán Meal-kit. Mục tiêu của dự án **không** phải làm LightGBM thắng Most Popular; mọi kết quả,
> kể cả bất lợi, đều được báo cáo.

## 1. Cấu trúc thư mục

```
├── Foodcom/                         # dữ liệu nguồn (bạn đặt vào): recipes.csv, reviews.csv  (KHÔNG bị sửa)
├── src/mealkit/                     # toàn bộ hàm dùng chung
│   ├── config.py                    # cấu hình trung tâm (QUICK/FULL, seed, cửa sổ, tỷ lệ âm, ...)
│   ├── io_utils.py                  # logging, tiến độ, cache theo khóa, sao lưu trước khi ghi đè
│   ├── data.py                      # đọc, kiểm toán, làm sạch, liên kết, nhãn, chia thời gian, Ground Truth
│   ├── features.py                  # đặc trưng point-in-time (TF-IDF, scaler, hồ sơ người dùng, SVD)
│   ├── negatives.py                 # 5 chiến lược mẫu âm + tập ứng viên đánh giá lồng nhau
│   ├── models.py                    # Random, Most Popular, Content-Based, BPR-MF, ALS, LightGBM
│   ├── metrics.py  evaluation.py    # P/R/HR/NDCG/MAP/MRR/Coverage/Novelty/Diversity; Sampled & Full Ranking
│   ├── stats.py                     # bootstrap, hoán vị, Wilcoxon, Holm
│   ├── pipeline.py  analysis.py     # điều phối thực nghiệm và các phân tích
│   ├── bieu_do.py  bao_cao.py       # 10 biểu đồ; sinh EXPERIMENT_REPORT.md từ kết quả thật
│   ├── kiem_toan.py                 # bảng kiểm toán code notebook cũ
│   └── synthetic.py                 # dữ liệu GIẢ chỉ để kiểm thử mã
├── notebooks/                       # 01_xu_ly_du_lieu, 02_dac_trung_va_mo_hinh, 03_danh_gia_va_kiem_chung
├── tests/                           # unit test (metrics tính tay, chống rò rỉ, mẫu âm, ứng viên, thống kê)
├── tools/tao_notebook.py            # sinh lại 3 notebook từ mã nguồn
├── backup/                          # bản sao lưu 3 notebook cũ + notebook bổ sung
└── data/v2 | data/v2_quick/         # kết quả: cache/, artifacts/, bao_cao/ (CSV, Markdown), hinh/ (PNG)
```

## 2. Yêu cầu môi trường

Python ≥ 3.11 (đã dùng 3.13). `pip install -r requirements.txt`. Không cần GPU. Bộ nhớ khuyến nghị ≥ 16 GB cho chế độ FULL.
BPR-MF và ALS được cài đặt bằng NumPy, không cần thư viện `implicit` (khó cài trên Windows).

## 3. Chuẩn bị dữ liệu

Đặt `recipes.csv` và `reviews.csv` của Food.com vào thư mục `Foodcom/` cạnh `src/`. Thư mục gốc được tìm tự động
(thư mục chứa `src/mealkit`); muốn đặt chỗ khác thì đặt biến môi trường `MEALKIT_ROOT` (thư mục chứa `Foodcom/`).
Không có đường dẫn cứng trong mã.

## 4. Thứ tự chạy

1. `01_xu_ly_du_lieu.ipynb` — kiểm toán dữ liệu, làm sạch, nhãn, chia thời gian, Ground Truth.
2. `02_dac_trung_va_mo_hinh.ipynb` — đặc trưng point-in-time, báo cáo rò rỉ, chọn negative sampling, tối ưu siêu tham số, mô hình cuối.
3. `03_danh_gia_va_kiem_chung.ipynb` — so sánh mô hình, kiểm định, kích thước ứng viên, Full Ranking, ablation, nhiều seed, phổ biến, cold-start, cửa sổ, benchmark, biểu đồ, `EXPERIMENT_REPORT.md`.

## 5. QUICK và FULL

| | QUICK | FULL |
|---|---|---|
| Mục đích | bắt lỗi nhanh (phút) | kết quả dùng cho bài báo (nhiều giờ) |
| Dữ liệu | 10% người dùng (chọn bằng băm mã, không phụ thuộc kết quả) | toàn bộ |
| Bootstrap / hoán vị | 1.000 | 10.000 |
| Thử siêu tham số | 3 | 20 |
| Seed | 3 | 5 (42, 123, 2024, 2025, 2026) |
| Kích thước ứng viên | tới 999 | 49/99/499/999/4999 |
| Thư mục kết quả | `data/v2_quick/` | `data/v2/` |

Chọn chế độ bằng biến môi trường trước khi mở Jupyter: `set MEALKIT_MODE=FULL` (Windows CMD) hoặc `$env:MEALKIT_MODE="FULL"` (PowerShell).
**Chỉ kết quả FULL chạy trên dữ liệu thật mới được đưa vào bài báo.** Kết quả QUICK và mọi kết quả trên dữ liệu giả chỉ để kiểm tra mã.

## 6. Tái lập kết quả

- Seed trung tâm trong `config.py`; seed huấn luyện và seed lấy mẫu ứng viên là hai nguồn tách biệt.
- Ứng viên đánh giá được sinh bằng băm (người dùng, công thức, seed, mốc) nên không phụ thuộc thứ tự chạy và *lồng nhau* giữa các kích thước.
- Cache theo khóa gồm tham số, chữ ký file dữ liệu và mã nguồn module; đổi logic hoặc dữ liệu thì cache tự mất hiệu lực.
- Ghi đè file kết quả luôn sao lưu bản cũ vào `_sao_luu/` có dấu thời gian. Dữ liệu nguồn không bị ghi.
- `python -m pytest tests -q` để chạy unit test (dùng dữ liệu giả, vài giây).
- Các cột và định nghĩa nằm trong `EXPERIMENT_REPORT.md` sinh ra sau khi chạy notebook 03.

## 7. Tài liệu đi kèm

`CHANGELOG.md`, `RESEARCH_GAP_ANALYSIS.md`, `RESPONSE_TO_REVIEWERS.md`, `EXPERIMENT_REPORT.md` (sinh sau khi chạy).
