# EXPERIMENT_REPORT — chế độ FULL

> Báo cáo này được sinh tự động từ các file CSV kết quả thật trong `bao_cao/`. Không có số liệu nào được nhập tay. Dữ liệu là Food.com (đánh giá công thức), **không phải** dữ liệu giao dịch Meal-kit thật.

## 1. Cấu hình
```
che_do = FULL
cua_so_chinh = 180
cac_cua_so = (30, 90, 180, 365)
so_ung_vien_chinh = 999
cac_kich_thuoc_ung_vien = (49, 99, 499, 999, 4999)
cac_ty_le_am = (1, 5, 10, 20)
ty_le_am_chinh = 20
cac_k = (5, 10, 20)
seed_chinh = 42
cac_seed = (42, 123, 2024, 2025, 2026)
so_lan_bootstrap = 10000
so_lan_hoan_vi = 10000
so_nguoi_full_ranking = 1000
che_do_dac_trung = A
```

## 2. Chia dữ liệu theo thời gian
```
       tap  so_tuong_tac ty_le_pct  so_nguoi_dung  so_cong_thuc  so_tich_cuc                  ngay_dau                 ngay_cuoi
     Train        835606   70.0000         108559        189092       766102 2000-01-25 21:44:00+00:00 2010-06-25 05:54:32+00:00
Validation        179059   15.0000          47743         80752       155261 2010-06-25 05:57:57+00:00 2013-02-14 19:05:02+00:00
      Test        179059   15.0000         104357         60568       139572 2013-02-14 19:11:31+00:00 2020-12-28 03:07:10+00:00
```

## 3. Ground Truth (Validation/Test, các cửa sổ)
```
       tap  so_ngay  cua_so_day_du  nguoi_dung_co_ground_truth  so_ground_truth gt_moi_nguoi_trung_binh gt_moi_nguoi_trung_vi
validation       30           True                        2600             6802                  2.6162                1.0000
validation       90           True                        4467            14350                  3.2124                1.0000
validation      180           True                        6666            25648                  3.8476                1.0000
validation      365           True                        9247            49526                  5.3559                2.0000
      test       30           True                        1044             2678                  2.5651                1.0000
      test       90           True                        2023             7765                  3.8384                1.0000
      test      180           True                        3138            14144                  4.5073                1.0000
      test      365           True                        4780            24797                  5.1877                1.0000
```

## 4. So sánh mô hình (ứng viên = Ground Truth + 999 mẫu chưa quan sát)
```
             mo_hinh NDCG@10 NDCG@10_ci95_thap NDCG@10_ci95_cao   R@10  HR@10    MAP    MRR Coverage@10 Novelty@10 Diversity@10  so_nguoi
 LightGBM LambdaRank  0.3074            0.2955           0.3198 0.3881 0.5453 0.2567 0.3521      0.0171    11.2172       0.9072      3138
              BPR-MF  0.2849            0.2735           0.2968 0.3679 0.5233 0.2355 0.3264      0.0159    11.1581       0.9206      3138
        Most Popular  0.2847            0.2730           0.2969 0.3636 0.5147 0.2380 0.3296      0.0138    11.0831       0.9210      3138
      ALS (implicit)  0.2727            0.2606           0.2847 0.3298 0.4892 0.2251 0.3221      0.0351    11.9394       0.9224      3138
Content-Based TF-IDF  0.0296            0.0259           0.0333 0.0458 0.1039 0.0273 0.0484      0.0576    15.7516       0.6621      3138
              Random  0.0065            0.0051           0.0079 0.0081 0.0382 0.0101 0.0180      0.0736    15.9651       0.9434      3138
```

**Mô hình có NDCG@10 cao nhất trên Test: LightGBM LambdaRank.** (Kết luận về ý nghĩa thống kê xem mục 5.)

## 5. Kiểm định thống kê (ghép cặp theo người dùng, hiệu chỉnh Holm)
```
          mo_hinh_A            mo_hinh_B chenh_lech ci95_thap ci95_cao p_hoan_vi_holm p_wilcoxon_holm cohen_dz               ket_luan
LightGBM LambdaRank               Random     0.3010    0.2891   0.3133         0.0005          0.0000   0.8660 A tốt hơn B có ý nghĩa
LightGBM LambdaRank         Most Popular     0.0227    0.0182   0.0272         0.0005          0.0000   0.1756 A tốt hơn B có ý nghĩa
LightGBM LambdaRank Content-Based TF-IDF     0.2779    0.2661   0.2903         0.0005          0.0000   0.7947 A tốt hơn B có ý nghĩa
LightGBM LambdaRank               BPR-MF     0.0225    0.0177   0.0273         0.0005          0.0000   0.1634 A tốt hơn B có ý nghĩa
LightGBM LambdaRank       ALS (implicit)     0.0347    0.0272   0.0423         0.0005          0.0000   0.1615 A tốt hơn B có ý nghĩa
```


## 6. Kích thước tập ứng viên
```
             mo_hinh  so_mau_am NDCG@10  HR@10   R@10
              Random         49  0.1243 0.3576 0.1986
              Random         99  0.0659 0.2192 0.0989
              Random        499  0.0152 0.0739 0.0209
              Random        999  0.0065 0.0382 0.0081
              Random       4999  0.0011 0.0073 0.0018
        Most Popular         49  0.6373 0.8576 0.7501
        Most Popular         99  0.5492 0.7865 0.6609
        Most Popular        499  0.3591 0.6068 0.4544
        Most Popular        999  0.2847 0.5147 0.3636
        Most Popular       4999  0.1548 0.3362 0.2077
Content-Based TF-IDF         49  0.2404 0.5379 0.3573
Content-Based TF-IDF         99  0.1522 0.3830 0.2211
Content-Based TF-IDF        499  0.0505 0.1663 0.0754
Content-Based TF-IDF        999  0.0296 0.1039 0.0458
Content-Based TF-IDF       4999  0.0073 0.0319 0.0111
              BPR-MF         49  0.6444 0.8623 0.7543
              BPR-MF         99  0.5562 0.7916 0.6671
              BPR-MF        499  0.3600 0.6093 0.4543
              BPR-MF        999  0.2849 0.5233 0.3679
              BPR-MF       4999  0.1453 0.3321 0.2043
      ALS (implicit)         49  0.5534 0.7693 0.6388
      ALS (implicit)         99  0.4732 0.6820 0.5401
      ALS (implicit)        499  0.3308 0.5468 0.3913
      ALS (implicit)        999  0.2727 0.4892 0.3298
      ALS (implicit)       4999  0.1501 0.3282 0.1964
 LightGBM LambdaRank         49  0.6629 0.8728 0.7724
 LightGBM LambdaRank         99  0.5738 0.7999 0.6773
 LightGBM LambdaRank        499  0.3836 0.6335 0.4804
 LightGBM LambdaRank        999  0.3074 0.5453 0.3881
 LightGBM LambdaRank       4999  0.1654 0.3623 0.2238
```

## 7. Sampled so với Full Ranking
```
             mo_hinh        giao_thuc NDCG@10  HR@10   R@10  so_nguoi hang_NDCG@10_trong_giao_thuc
              Random Sampled (GT+999)  0.0064 0.0420 0.0071      1000                       6.0000
              Random     Full Ranking  0.0000 0.0000 0.0000      1000                       6.0000
        Most Popular Sampled (GT+999)  0.2760 0.5000 0.3463      1000                       2.0000
        Most Popular     Full Ranking  0.0125 0.0400 0.0201      1000                       1.0000
Content-Based TF-IDF Sampled (GT+999)  0.0281 0.1030 0.0455      1000                       5.0000
Content-Based TF-IDF     Full Ranking  0.0003 0.0010 0.0010      1000                       5.0000
              BPR-MF Sampled (GT+999)  0.2751 0.5100 0.3491      1000                       3.0000
              BPR-MF     Full Ranking  0.0074 0.0270 0.0113      1000                       4.0000
      ALS (implicit) Sampled (GT+999)  0.2659 0.4820 0.3152      1000                       4.0000
      ALS (implicit)     Full Ranking  0.0123 0.0380 0.0193      1000                       2.0000
 LightGBM LambdaRank Sampled (GT+999)  0.3007 0.5310 0.3753      1000                       1.0000
 LightGBM LambdaRank     Full Ranking  0.0121 0.0430 0.0182      1000                       3.0000
```

## 8. Negative sampling
```
chien_luoc      ty_le_am  so_mau_am NDCG@10_validation NDCG@10_test  duoc_chon_theo_validation
ngau_nhien           1:1     251747             0.2734       0.3069                      False
ngau_nhien           1:5    1258735             0.2750       0.3054                      False
ngau_nhien          1:10    2517470             0.2751       0.3054                      False
ngau_nhien          1:20    5034940             0.2765       0.3065                       True
  pho_bien           1:1     251747             0.2495       0.2843                      False
  pho_bien           1:5    1258735             0.2531       0.2900                      False
  pho_bien          1:10    2517470             0.2525       0.2921                      False
  pho_bien          1:20    5034940             0.2488       0.2862                      False
  quan_sat           1:1      21056             0.0805       0.0576                      False
  quan_sat           1:5      22366             0.0971       0.0676                      False
  quan_sat          1:10      22384             0.0899       0.0628                      False
  quan_sat          1:20      22384             0.0899       0.0628                      False
       kho           1:1     251747             0.0030       0.0025                      False
       kho           1:5    1258735             0.0031       0.0022                      False
       kho          1:10    2517470             0.0031       0.0022                      False
       kho          1:20    5034940             0.0031       0.0022                      False
   hon_hop           1:1     251745             0.2475       0.2682                      False
   hon_hop           1:5    1258633             0.2683       0.2993                      False
   hon_hop          1:10    2517084             0.2698       0.3037                      False
   hon_hop          1:20    5033435             0.2647       0.2979                      False
ngau_nhien cu_99_co_dinh    7137801             0.2743       0.3036                      False
```

## 9. Ablation (Test)
```
ma                             mo_ta  so_dac_trung NDCG@10 delta_NDCG@10_so_voi_A0 ci95_thap ci95_cao                           ket_luan
A0                        Full Model            28  0.3074                  0.0000    0.0000   0.0000                        mốc so sánh
A1             Bỏ đặc trưng phổ biến            23  0.1894                 -0.1181   -0.1277  -0.1088  giảm có ý nghĩa (CI không chứa 0)
A2   Bỏ đặc trưng lịch sử người dùng            23  0.3045                 -0.0030   -0.0059  -0.0001  giảm có ý nghĩa (CI không chứa 0)
A3   Bỏ đặc trưng nguyên liệu/TF-IDF            25  0.2968                 -0.0107   -0.0140  -0.0074  giảm có ý nghĩa (CI không chứa 0)
A4        Bỏ đặc trưng thời gian nấu            26  0.3061                 -0.0014   -0.0039   0.0013 không khác biệt rõ rệt (CI chứa 0)
A5           Bỏ đặc trưng dinh dưỡng            17  0.3029                 -0.0045   -0.0073  -0.0017  giảm có ý nghĩa (CI không chứa 0)
A6 Bỏ đặc trưng liên quan độ tin cậy            26  0.3078                  0.0004   -0.0020   0.0028 không khác biệt rõ rệt (CI chứa 0)
A7            Chỉ đặc trưng phổ biến             5  0.2929                 -0.0145   -0.0184  -0.0107  giảm có ý nghĩa (CI không chứa 0)
```

## 10. Thiên lệch độ phổ biến
```
             mo_hinh            nhom_pho_bien Recall@10_nhom ty_le_cho_top10_pct
              Random head (10% phổ biến nhất)         0.0106             10.3920
              Random           mid (40% tiếp)         0.0112             40.0159
              Random       tail (50% còn lại)         0.0078             49.5921
        Most Popular head (10% phổ biến nhất)         0.3845            100.0000
        Most Popular           mid (40% tiếp)         0.0000              0.0000
        Most Popular       tail (50% còn lại)         0.0000              0.0000
Content-Based TF-IDF head (10% phổ biến nhất)         0.0387             14.8407
Content-Based TF-IDF           mid (40% tiếp)         0.0228             40.4207
Content-Based TF-IDF       tail (50% còn lại)         0.0170             44.7387
              BPR-MF head (10% phổ biến nhất)         0.4001             99.9586
              BPR-MF           mid (40% tiếp)         0.0005              0.0414
              BPR-MF       tail (50% còn lại)         0.0000              0.0000
      ALS (implicit) head (10% phổ biến nhất)         0.3758             93.6329
      ALS (implicit)           mid (40% tiếp)         0.0074              6.3639
      ALS (implicit)       tail (50% còn lại)         0.0000              0.0032
 LightGBM LambdaRank head (10% phổ biến nhất)         0.4146             99.5379
 LightGBM LambdaRank           mid (40% tiếp)         0.0145              0.3505
 LightGBM LambdaRank       tail (50% còn lại)         0.0057              0.1115
```

## 11. Cold-start
```
             mo_hinh  loai_nhom                              nhom  so_nguoi NDCG@10 Recall@10_nhom
              Random nguoi_dung                       1 tương tác  468.0000  0.0020               
              Random nguoi_dung                               2-4  546.0000  0.0052               
              Random nguoi_dung                              5-19  889.0000  0.0039               
              Random nguoi_dung                               20+ 1235.0000  0.0106               
              Random  cong_thuc cong_thuc_moi (0 tương tác dương)                           0.0068
              Random  cong_thuc         cong_thuc_da_co_tuong_tac                           0.0109
        Most Popular nguoi_dung                       1 tương tác  468.0000  0.2595               
        Most Popular nguoi_dung                               2-4  546.0000  0.2823               
        Most Popular nguoi_dung                              5-19  889.0000  0.2871               
        Most Popular nguoi_dung                               20+ 1235.0000  0.2937               
        Most Popular  cong_thuc cong_thuc_moi (0 tương tác dương)                           0.0000
        Most Popular  cong_thuc         cong_thuc_da_co_tuong_tac                           0.2373
Content-Based TF-IDF nguoi_dung                       1 tương tác  468.0000  0.0236               
Content-Based TF-IDF nguoi_dung                               2-4  546.0000  0.0217               
Content-Based TF-IDF nguoi_dung                              5-19  889.0000  0.0271               
Content-Based TF-IDF nguoi_dung                               20+ 1235.0000  0.0371               
Content-Based TF-IDF  cong_thuc cong_thuc_moi (0 tương tác dương)                           0.0175
Content-Based TF-IDF  cong_thuc         cong_thuc_da_co_tuong_tac                           0.0324
              BPR-MF nguoi_dung                       1 tương tác  468.0000  0.2588               
              BPR-MF nguoi_dung                               2-4  546.0000  0.2861               
              BPR-MF nguoi_dung                              5-19  889.0000  0.2853               
              BPR-MF nguoi_dung                               20+ 1235.0000  0.2941               
              BPR-MF  cong_thuc cong_thuc_moi (0 tương tác dương)                           0.0000
              BPR-MF  cong_thuc         cong_thuc_da_co_tuong_tac                           0.2471
      ALS (implicit) nguoi_dung                       1 tương tác  468.0000  0.1796               
      ALS (implicit) nguoi_dung                               2-4  546.0000  0.2400               
      ALS (implicit) nguoi_dung                              5-19  889.0000  0.2995               
      ALS (implicit) nguoi_dung                               20+ 1235.0000  0.3032               
      ALS (implicit)  cong_thuc cong_thuc_moi (0 tương tác dương)                           0.0000
      ALS (implicit)  cong_thuc         cong_thuc_da_co_tuong_tac                           0.2346
 LightGBM LambdaRank nguoi_dung                       1 tương tác  468.0000  0.2799               
 LightGBM LambdaRank nguoi_dung                               2-4  546.0000  0.2974               
 LightGBM LambdaRank nguoi_dung                              5-19  889.0000  0.3178               
 LightGBM LambdaRank nguoi_dung                               20+ 1235.0000  0.3148               
 LightGBM LambdaRank  cong_thuc cong_thuc_moi (0 tương tác dương)                           0.0038
 LightGBM LambdaRank  cong_thuc         cong_thuc_da_co_tuong_tac                           0.2617
```

## 12. Cửa sổ đánh giá
```
       tap  cua_so_ngay             mo_hinh  so_nguoi  so_ground_truth  cua_so_day_du NDCG@10
validation           30        Most Popular      2600             6802           True  0.2304
validation           30 LightGBM LambdaRank      2600             6802           True  0.2568
validation           90        Most Popular      4467            14350           True  0.2620
validation           90 LightGBM LambdaRank      4467            14350           True  0.2828
validation          180        Most Popular      6666            25648           True  0.2607
validation          180 LightGBM LambdaRank      6666            25648           True  0.2771
validation          365        Most Popular      9247            49526           True  0.2744
validation          365 LightGBM LambdaRank      9247            49526           True  0.2899
      test           30        Most Popular      1044             2678           True  0.2504
      test           30 LightGBM LambdaRank      1044             2678           True  0.2953
      test           90        Most Popular      2023             7765           True  0.2714
      test           90 LightGBM LambdaRank      2023             7765           True  0.3020
      test          180        Most Popular      3138            14144           True  0.2847
      test          180 LightGBM LambdaRank      3138            14144           True  0.3074
      test          365        Most Popular      4780            24797           True  0.3081
      test          365 LightGBM LambdaRank      4780            24797           True  0.3275
```

## 13. Benchmark thời gian
```
             mo_hinh thoi_gian_huan_luyen_giay cham_diem_sampled_ms_moi_nguoi cham_diem_full_ms_moi_nguoi so_dac_trung   so_cay kich_thuoc_mo_hinh_KB
              Random                    0.0000                         0.0562                     67.2132                                            
        Most Popular                    0.0000                         0.0131                     28.3766                                            
Content-Based TF-IDF                    0.0000                         0.4475                     50.7115                                            
              BPR-MF                   15.9119                         0.1255                     47.4216                                            
      ALS (implicit)                   58.8034                         0.1194                     33.9555                                            
 LightGBM LambdaRank                   90.7308                         2.6609                   1133.3510      28.0000 169.0000             1123.0898
```

## 14. Nhiều seed (trung bình ± độ lệch chuẩn của NDCG@10)
```
          nguon              mo_hinh   mean    std    min    max
seed_huan_luyen       ALS (implicit) 0.2678 0.0028 0.2662 0.2727
seed_huan_luyen               BPR-MF 0.2838 0.0007 0.2833 0.2849
seed_huan_luyen  LightGBM LambdaRank 0.3067 0.0018 0.3047 0.3094
seed_huan_luyen               Random 0.0073 0.0010 0.0060 0.0085
  seed_ung_vien       ALS (implicit) 0.2716 0.0012 0.2699 0.2727
  seed_ung_vien               BPR-MF 0.2836 0.0020 0.2812 0.2857
  seed_ung_vien Content-Based TF-IDF 0.0300 0.0007 0.0293 0.0310
  seed_ung_vien  LightGBM LambdaRank 0.3065 0.0018 0.3040 0.3088
  seed_ung_vien         Most Popular 0.2843 0.0008 0.2830 0.2850
  seed_ung_vien               Random 0.0071 0.0006 0.0065 0.0079
```

## 15. Giới hạn và lưu ý
- Food.com là dữ liệu đánh giá công thức, không phải giao dịch Meal-kit; kết quả không suy ra trực tiếp cho thị trường Meal-kit.
- Chỉ số trên tập ứng viên lấy mẫu (sampled) có thiên lệch so với xếp hạng toàn danh mục; xem mục 6–7.
- Công thức chưa quan sát được coi là 'giả định âm' khi huấn luyện, không phải phản hồi tiêu cực thật.
- Người dùng được đưa vào đánh giá phải có lịch sử tích cực trước mốc, nên kết quả không áp dụng cho người dùng hoàn toàn mới.
- Test chỉ dùng để kiểm chứng cấu hình đã chọn trên Validation.
