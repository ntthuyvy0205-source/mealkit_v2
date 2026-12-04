# CHANGELOG — phiên bản 2.0.0

Phiên bản trước (3 notebook kiểu kiểm toán, logic nằm trong cell) được sao lưu nguyên vẹn ở `backup/`.
Phiên bản này đưa logic vào `src/mealkit/`, giữ ba notebook, sinh lại bằng `tools/tao_notebook.py`.
Chú thích: "cell cũ" là chỉ số cell (từ 0) trong notebook cũ.

| File / module mới | Cell hoặc bước cũ | Logic cũ | Logic mới | Lý do | Vấn đề được khắc phục |
|---|---|---|---|---|---|
| `features.py` (`BienDoi`, `BoiCanh`) | NB02 cell 18 (TF-IDF), cell 27 (StandardScaler) | Fit một lần trên công thức trước Validation, dùng chung cho cả 19 mốc huấn luyện | Fit tại từng mốc trên công thức đăng ≤ mốc (A), hoặc đóng băng tại mốc đầu (B); chế độ `cu` chỉ để đo rò rỉ; assertion ngày đăng ≤ mốc | Mốc huấn luyện sớm đang dùng IDF/scaler học từ công thức đăng sau đó | Rò rỉ thời gian trong đặc trưng nội dung |
| `features.bao_cao_ro_ri` | (chưa có) | — | Báo cáo từng mốc: số công thức tương lai, từ chỉ có ở tương lai, độ lệch IDF/scaler | Cần bằng chứng định lượng, không chỉ khẳng định | Thiếu kiểm tra rò rỉ |
| `data.gan_nhan` | NB01 cell 23 | `thich` nhị phân: 4–5 = 1, 1–3 = 0, 0 = NaN | 4 loại phản hồi, `nhan_lien_quan` 3/2/1/0/−1, `trong_so_tin_cay`; `thich` giữ lại để đối chiếu | 3 sao là trung lập; 0 sao không phải phản hồi âm; chưa quan sát ≠ không thích | Gộp nhãn mất thông tin |
| `data.lien_ket_danh_gia` | NB01 cell 15–20 | Liên kết và lọc qua nhiều file CSV trung gian | Một hàm có nhật ký từng bước; thời điểm = ngày nộp; loại đánh giá trước ngày đăng; giữ tương tác sớm nhất mỗi cặp | Dễ lệch giữa các file; cần truy vết | Nguy cơ không nhất quán; tương tác trước khi công thức tồn tại |
| `data.kiem_toan_du_lieu_goc` | NB01 cell 4–5 | In kết quả ra màn hình | Bảng CSV chỉ đọc (thiếu, trùng, rating, mã, ngày, chỉnh sửa sau nộp) | Lưu vết kiểm toán | Không có bằng chứng lưu được |
| `data.tao_muc_tieu` / `tao_giai_doan_danh_gia` | NB01 cell 59–64 | Ground Truth cửa sổ 180 ngày, nhiều file | Một định nghĩa duy nhất dùng cho mọi mô hình; thống kê từng bước lọc; cửa sổ 30/90/180/365; cờ `cua_so_day_du` | Bảo đảm cùng điều kiện đánh giá | Khó đối chiếu giữa mô hình; không có độ nhạy cửa sổ |
| `negatives.py` | NB02 cell 65 | Một cách lấy mẫu âm (seed 42), tối đa 99 mẫu/nhóm | 5 chiến lược (ngẫu nhiên, phổ biến, quan sát, khó, hỗn hợp) × tỷ lệ 1:1/5/10/20 + cấu hình cũ; chọn trên Validation | Kết quả có thể phụ thuộc chiến lược âm | Thiếu phân tích độ nhạy mẫu âm |
| `negatives.tao_ung_vien_danh_gia` | NB01 cell 73–81 | 999 mẫu chưa quan sát/người dùng | Hoán vị băm theo (seed, mốc, người dùng); tập lồng nhau 49⊂99⊂499⊂999⊂4999; loại món đã tương tác | Kích thước ứng viên so sánh được, tái lập | Khác biệt do may rủi lấy mẫu |
| `metrics.py`, `evaluation.py` | NB03 cell 5, 9 | P/R/NDCG@10, Coverage@10 | P/R/HR/NDCG@5/10/20, MAP, MRR, Coverage, Novelty, Diversity; quy tắc hòa điểm thống nhất; Full Ranking chia khối | Sampled metrics có thể sai lệch | Thiếu chỉ số, thiếu Full Ranking |
| `models.py` | NB02 cell 95–110 | LightGBM tham số cố định | Thêm Random, Content-Based, BPR-MF, ALS (NumPy); LightGBM `LGBMRanker` với siêu tham số tìm trên Validation, nhãn nhị phân/nhiều mức/trọng số | Baseline yếu làm kết luận khó bảo vệ | Thiếu baseline mạnh, không tối ưu siêu tham số |
| `stats.py` | NB03 cell 13 | Paired bootstrap 5.000 lần, 9 phép so sánh | Bootstrap ≥ 10.000, hoán vị dấu, Wilcoxon, Holm, Cohen's dz | Nhiều phép so sánh | Không hiệu chỉnh đa so sánh |
| `analysis.py` | (chưa có) | — | Ablation A0–A7; nhiều seed (tách seed huấn luyện/ứng viên); thiên lệch phổ biến; cold-start; cửa sổ đánh giá; benchmark; ảnh hưởng rò rỉ cu/A/B; so sánh chế độ nhãn | Theo yêu cầu nghiên cứu | Không có các phân tích này |
| `config.py`, `io_utils.py` | NB01 cell 2–32; NB03 cell 38–42 | `ROOT = Path(r"D:\Downloads\MealKit_DuLieu")` lặp trong nhiều cell | Cấu hình trung tâm, `MEALKIT_ROOT`, QUICK/FULL, cache theo khóa, sao lưu trước khi ghi đè | Tái lập, an toàn dữ liệu | Đường dẫn cứng, cài đặt ngầm |
| `bieu_do.py`, `bao_cao.py` | NB03 cell 15–26 | Vẽ rời rạc | 10 biểu đồ từ kết quả thật (palette đã kiểm tra CVD, nhãn giá trị trực tiếp); `EXPERIMENT_REPORT.md` sinh từ CSV | Không có số liệu nhập tay | Nguy cơ lệch giữa bảng/hình và kết quả |
| `tests/` | (chưa có) | — | 16 unit test: metric tính tay, hòa điểm, chia thời gian, nhãn, Ground Truth, bất biến khi tương lai bị sửa, lưới = cặp, ứng viên lồng nhau, mẫu âm, chế độ nhãn | Bảo đảm đúng trước khi chạy dữ liệu thật | Lỗi logic im lặng |

## Chưa thay đổi có chủ đích
- Global Temporal Split 70/15/15; cửa sổ 180 ngày; multi-positive Ground Truth; mốc huấn luyện bắt đầu +365 ngày, bước 180 ngày (bản cũ: 19 mốc).
- Mốc Validation/Test cũ (25/06/2010 05:57:57 UTC; 14/02/2013 19:11:31 UTC) được giữ làm giá trị tham chiếu; notebook 01 bước 10 đối chiếu khi chạy FULL.
- Rule-Based scoring cũ **không** được cài lại trong v2 (bản cũ cho kết quả thấp nhất); thay bằng Content-Based TF-IDF. Nếu cần giữ để báo cáo, lấy từ `backup/`.

## Hạn chế của lần kiểm thử này
Mọi chạy thử đều trên dữ liệu **giả** sinh bởi `synthetic.py`; chưa chạy dữ liệu Food.com thật nên chưa có kết quả nào dùng được cho bài báo.
