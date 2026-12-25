# Mô hình trạm xe đạp

Mỗi trạm, mỗi ngày: khách thuê xe (xe_thue), khách trả xe (xe_tra), ba ngày một lần xe tải mang thêm hoặc chở bớt xe để trạm về nửa số chỗ (xe_dieu_phoi, số dương là mang tới), cuối ngày còn xe_cuoi_ngay. khach_hut là số khách tới mà không có xe.

- Lượng khách trả lấy từ cảm biến ở từng trạm, đo năm ngoái, đã ghép vào mô hình theo ngày.
- Mỗi ngày một trạm có thể có một xe hỏng, xe hỏng được đưa về xưởng.
- Kịch bản tuần mưa: lượt thuê và trả giảm còn 45 % ở mọi trạm, từ ngày 50 tới ngày 63.
- tram.csv: quận, số chỗ và ghi chú của từng trạm.
