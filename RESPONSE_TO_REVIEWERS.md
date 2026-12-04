# RESPONSE_TO_REVIEWERS

Lưu ý quan trọng: tại thời điểm viết, **chưa có kết quả chạy FULL trên dữ liệu Food.com thật**. Các cột "Bằng chứng thực nghiệm mới" trỏ tới file CSV sẽ được tạo khi chạy notebook ở chế độ FULL; sau khi chạy xong, tác giả phải điền số liệu thật vào bản này và vào bài báo. Không số liệu nào từ lần chạy thử trên dữ liệu giả được dùng.

---

## 1. Temporal Data Leakage
- **Nội dung phản biện:** Đặc trưng/biến đổi có thể dùng thông tin sau thời điểm dự đoán.
- **Vấn đề ở bản cũ:** TF-IDF và StandardScaler fit một lần trên công thức trước mốc Validation, rồi dùng cho cả 19 mốc huấn luyện; mốc sớm vì vậy dùng IDF/phân phối học từ công thức đăng muộn hơn.
- **Phương pháp chỉnh sửa:** Fit tại từng mốc chỉ trên công thức đăng ≤ mốc (chế độ A), hoặc đóng băng tại mốc đầu (B); chế độ `cu` giữ lại chỉ để đo ảnh hưởng. Có assertion và báo cáo rò rỉ.
- **Vị trí code:** `src/mealkit/features.py` (`BienDoi`, `BoiCanh`, `bao_cao_ro_ri`); `tests/test_du_lieu_va_ro_ri.py`; NB02 các bước đặc trưng, NB03 bước ảnh hưởng rò rỉ.
- **Bằng chứng thực nghiệm mới:** Unit test: đổi dữ liệu tương lai thì đặc trưng chế độ A không đổi, chế độ `cu` đổi (đúng kỳ vọng). Số liệu thật: `bao_cao_kiem_tra_data_leakage.csv`, `ket_qua_anh_huong_ro_ri.csv` — **cần chạy FULL**.
- **Hạn chế còn tồn tại:** Chưa biết rò rỉ làm thay đổi kết quả bao nhiêu trên dữ liệu thật; phần SVD cộng tác dùng tương tác trước mốc nên đúng thời gian nhưng chưa có đối chứng riêng.

## 2. TF-IDF / chuẩn hóa
- **Nội dung phản biện:** Biến đổi học từ toàn bộ dữ liệu.
- **Vấn đề ở bản cũ:** Như mục 1.
- **Phương pháp chỉnh sửa:** Như mục 1; so sánh A/B/cu.
- **Vị trí code:** `features.py`; `analysis.anh_huong_ro_ri`.
- **Bằng chứng mới:** `ket_qua_anh_huong_ro_ri.csv` (cần FULL).
- **Hạn chế:** Chế độ B (đóng băng mốc đầu) có thể thiếu từ vựng của công thức mới; đánh đổi này được đo chứ không loại bỏ.

## 3. Relevance Label
- **Nội dung phản biện:** Nhãn nhị phân gộp 3 sao và 1–2 sao; chưa quan sát bị coi là không thích.
- **Vấn đề ở bản cũ:** `thich` = 1 nếu 4–5 sao, 0 nếu 1–3 sao; 0 sao bị bỏ.
- **Phương pháp chỉnh sửa:** 4 loại phản hồi (dương/trung lập/âm/không xác định); nhãn liên quan 3/2/1/0/−1; ba chế độ huấn luyện (nhị phân, nhiều mức, trọng số tin cậy); 0 sao không phải phản hồi âm; ứng viên chưa quan sát không được gọi là "không thích".
- **Vị trí code:** `data.gan_nhan`, `negatives.lay_mau_huan_luyen(che_do_nhan=...)`, `analysis.so_sanh_che_do_nhan`; NB01 bước nhãn, NB02 bước 4b.
- **Bằng chứng mới:** `thong_ke_nhan_lien_quan.csv`, `ket_qua_che_do_nhan.csv` (cần FULL).
- **Hạn chế:** Ground Truth vẫn chỉ tính 4–5 sao là liên quan; mức trọng số 0.5 cho âm giả định là siêu tham số chưa được tối ưu sâu.

## 4. Negative Sampling
- **Nội dung phản biện:** Kết quả phụ thuộc cách lấy mẫu âm, có thể có false negative.
- **Vấn đề ở bản cũ:** Một chiến lược, 99 mẫu cố định, seed 42.
- **Phương pháp chỉnh sửa:** 5 chiến lược × tỷ lệ 1:1/5/10/20 + cấu hình cũ; chọn trên Validation (không dùng Test); báo cáo mọi cấu hình, kể cả cấu hình kém.
- **Vị trí code:** `negatives.py`, `analysis.nhay_cam_negative_sampling`; NB02.
- **Bằng chứng mới:** `ket_qua_negative_sampling.csv` (cần FULL).
- **Hạn chế:** Mẫu âm khó (dựa SVD) có nguy cơ false negative cao; không có cách loại bỏ hoàn toàn khi dữ liệu chỉ có phản hồi ngầm.

## 5. Candidate Sampling
- **Nội dung phản biện:** Sampled metrics có thể làm sai lệch thứ hạng mô hình.
- **Vấn đề ở bản cũ:** Chỉ đánh giá trên 999 mẫu chưa quan sát.
- **Phương pháp chỉnh sửa:** Tập ứng viên lồng nhau 49/99/499/999/4999; Full Ranking chia khối; so sánh Sampled với Full; quy tắc hòa điểm thống nhất.
- **Vị trí code:** `negatives.tao_ung_vien_danh_gia`, `evaluation.py`, `analysis.kich_thuoc_ung_vien`, `analysis.sampled_vs_full`; NB03.
- **Bằng chứng mới:** `ket_qua_candidate_size.csv`, `ket_qua_full_ranking.csv` (cần FULL).
- **Hạn chế:** Full Ranking của LightGBM chạy trên mẫu người dùng (mặc định 1.000) để kiểm soát thời gian, nên không hoàn toàn cùng tập người dùng với đánh giá đầy đủ; người dùng hoàn toàn mới không được đánh giá.

## 6. Statistical Significance
- **Nội dung phản biện:** Chênh lệch nhỏ (~3%) chưa chứng minh ý nghĩa; nhiều phép so sánh.
- **Vấn đề ở bản cũ:** Bootstrap 5.000, không hiệu chỉnh đa so sánh, một seed.
- **Phương pháp chỉnh sửa:** Bootstrap ghép cặp ≥ 10.000, hoán vị dấu, Wilcoxon, hiệu chỉnh Holm, Cohen's dz; 5 seed (tách seed huấn luyện và seed lấy mẫu ứng viên).
- **Vị trí code:** `stats.py`, `analysis.kiem_dinh_thong_ke`, `analysis.nhieu_seed`; NB03.
- **Bằng chứng mới:** `ket_qua_statistical_test.csv`, `ket_qua_multiple_seeds.csv` (cần FULL).
- **Hạn chế:** Bootstrap theo người dùng, giả định độc lập giữa người dùng; kết quả có thể là "không khác biệt có ý nghĩa" và sẽ được báo cáo đúng như vậy.

## 7. Ablation
- **Nội dung phản biện:** Chưa rõ đóng góp từng nhóm đặc trưng.
- **Vấn đề ở bản cũ:** Không có ablation huấn luyện lại.
- **Phương pháp chỉnh sửa:** A0–A7, mỗi cấu hình huấn luyện lại hoàn toàn; báo cáo cả khi bỏ nhóm mà điểm không giảm.
- **Vị trí code:** `pipeline.CAC_CAU_HINH_ABLATION`, `analysis.ablation`; NB03.
- **Bằng chứng mới:** `ket_qua_ablation.csv` (cần FULL).
- **Hạn chế:** Tín hiệu cộng tác đi qua `diem_svd`, không phải mô hình cộng tác độc lập; nhóm đặc trưng tương quan nên đóng góp biên có thể bị đánh giá thấp.

## 8. Cold-start
- **Nội dung phản biện:** Chưa đánh giá người dùng/công thức mới.
- **Vấn đề ở bản cũ:** Không có phân tích.
- **Phương pháp chỉnh sửa:** Chia nhóm theo độ dài lịch sử và công thức mới/cũ, báo cáo riêng.
- **Vị trí code:** `analysis.khoi_dau_lanh`; NB03.
- **Bằng chứng mới:** `ket_qua_cold_start.csv` (cần FULL).
- **Hạn chế:** **Chưa giải quyết** cold-start người dùng mới hoàn toàn: Ground Truth yêu cầu có lịch sử tích cực, và chưa có cơ chế gợi ý riêng cho nhóm này.

## 9. Giới hạn dữ liệu Food.com
- **Nội dung phản biện:** Food.com là dữ liệu đánh giá công thức, không phải giao dịch Meal-kit.
- **Vấn đề ở bản cũ:** Bài viết diễn đạt gần với bài toán Meal-kit thực tế.
- **Phương pháp chỉnh sửa:** Ghi rõ giới hạn trong README, `EXPERIMENT_REPORT.md` và bản thảo; không khẳng định kết quả áp dụng cho Meal-kit thương mại.
- **Vị trí code/tài liệu:** `README.md`, `bao_cao.py` (phần giới hạn).
- **Bằng chứng mới:** Không có — đây là giới hạn của dữ liệu, không giải quyết bằng thực nghiệm trên Food.com.
- **Hạn chế:** Vẫn là hạn chế chính của nghiên cứu; cần dữ liệu giao dịch thật để kiểm chứng.
