# RESEARCH_GAP_ANALYSIS

Trạng thái chỉ được ghi "Đã giải quyết" khi có **bằng chứng thực nghiệm thật**. Hiện chưa có lần chạy FULL trên dữ liệu Food.com thật, nên không mục nào đạt mức đó.
Quy ước: **Khắc phục một phần** = đã có cơ chế và unit test chứng minh logic đúng, chưa có số liệu thật; **Chưa kiểm chứng** = đã có code, cần chạy FULL; **Chưa giải quyết** = nằm ngoài khả năng của dữ liệu/thiết kế hiện tại.

| Bài báo | Điểm nghẽn | Phương pháp hiện tại (v1) | Phương pháp sau chỉnh sửa (v2) | Bằng chứng thực nghiệm | Mức độ giải quyết |
|---|---|---|---|---|---|
| Hu et al. 2008 | Chưa tương tác ≠ không thích | Nhãn nhị phân; 1–3 sao = 0 | 4 loại phản hồi, nhãn 3/2/1/0/−1, mẫu âm giả định tách khỏi âm thật | Unit test nhãn; `thong_ke_nhan_lien_quan.csv` (cần FULL) | Khắc phục một phần |
| Hu et al. 2008 | Cùng độ tin cậy cho mọi cặp chưa quan sát | Không có | `trong_so_tin_cay`; chế độ nhãn `tin_cay` (âm giả định 0.5) so với nhị phân/nhiều mức | `ket_qua_che_do_nhan.csv` (cần FULL) | Chưa kiểm chứng |
| Hu et al. 2008 | Thiếu đặc trưng nội dung | Có TF-IDF, thời gian, dinh dưỡng nhưng chưa point-in-time | Đặc trưng nội dung point-in-time; ablation A3–A5 | `ket_qua_ablation.csv` (cần FULL) | Chưa kiểm chứng |
| Hu et al. 2008 | Thiên lệch phổ biến | Chỉ Coverage@10 | Head/mid/tail, Coverage, Novelty, Diversity | `ket_qua_popularity_bias.csv` (cần FULL). Chỉ *đo*, chưa có kỹ thuật giảm thiên lệch | Khắc phục một phần |
| Hu et al. 2008 | Cold-start | Không đánh giá riêng | Nhóm người dùng theo độ dài lịch sử; công thức mới/cũ | `ket_qua_cold_start.csv` (cần FULL). Người dùng hoàn toàn mới *không* nằm trong đánh giá (Ground Truth yêu cầu lịch sử tích cực) và không có cơ chế gợi ý riêng | Chưa giải quyết (người dùng mới); Chưa kiểm chứng (nhóm ít tương tác) |
| Rendle et al. 2009 | Phụ thuộc chiến lược mẫu âm, false negative | Một cách lấy mẫu, 99 mẫu/nhóm | 5 chiến lược × 4 tỷ lệ + cấu hình cũ; chọn trên Validation | `ket_qua_negative_sampling.csv` (cần FULL). False negative vẫn không loại bỏ được, chỉ đo độ nhạy | Chưa kiểm chứng |
| Rendle et al. 2009 | Thiếu BPR-MF đối chứng | Không có | BPR-MF (NumPy) tinh chỉnh trên Validation | `ket_qua_so_sanh_mo_hinh.csv` (cần FULL) | Chưa kiểm chứng |
| He et al. 2017 | Dòng thời gian, một mục tiêu, tập ứng viên lấy mẫu | Global Temporal Split, multi-positive 180 ngày, 999 mẫu | Giữ split và multi-positive; kiểm tra đặc trưng theo thời gian; nhiều kích thước ứng viên; mọi mô hình cùng điều kiện | Test chống rò rỉ (qua); `bao_cao_kiem_tra_data_leakage.csv`, `ket_qua_anh_huong_ro_ri.csv` (cần FULL) | Khắc phục một phần (logic đã kiểm thử, tác động thực chưa đo) |
| Krichene & Rendle 2020 | Sampled metrics sai lệch; thứ hạng mô hình có thể đổi | Chỉ sampled-999 | Candidate size 49–4999 (lồng nhau); Sampled so với Full Ranking; so thứ hạng mô hình | `ket_qua_candidate_size.csv`, `ket_qua_full_ranking.csv` (cần FULL). Full Ranking của LightGBM chạy trên mẫu người dùng (`so_nguoi_full_ranking`) để kiểm soát thời gian | Chưa kiểm chứng |
| Krichene & Rendle 2020 | Không khẳng định 999 mẫu hết thiên lệch | Ngầm định coi 999 đủ | Không khẳng định; báo cáo song song với Full Ranking | Như trên | Chưa kiểm chứng |
| (Phản biện chung) | Ý nghĩa thống kê, đa so sánh | Bootstrap 5.000, không hiệu chỉnh | Bootstrap 10.000, hoán vị, Wilcoxon, Holm, effect size | `ket_qua_statistical_test.csv` (cần FULL); unit test Holm/bootstrap qua | Khắc phục một phần |
| (Phản biện chung) | Đóng góp từng nhóm đặc trưng | Không có | Ablation A0–A7 huấn luyện lại, báo cáo cả khi không giảm | `ket_qua_ablation.csv` (cần FULL) | Chưa kiểm chứng |
| (Phản biện chung) | Phương sai do seed | Một seed (42) | 5 seed, tách seed huấn luyện và seed ứng viên | `ket_qua_multiple_seeds.csv` (cần FULL) | Chưa kiểm chứng |
| (Phản biện chung) | Food.com ≠ dữ liệu Meal-kit thật | — | Ghi rõ trong mọi báo cáo | Không thể khắc phục bằng thực nghiệm trên Food.com | Chưa giải quyết |
| (Phản biện chung) | LightGBM chỉ hơn Most Popular ~3% (kết quả cũ) | Kết luận dựa trên chênh lệch nhỏ | Kiểm định ghép cặp + Holm + nhiều seed + Full Ranking; không đặt mục tiêu thắng | Cần FULL; kết luận có thể là "không khác biệt có ý nghĩa" và sẽ được báo cáo như vậy | Chưa kiểm chứng |
