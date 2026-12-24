# Mô phỏng thu gom rác, bản chạy thử

- Mỗi phường có một số điểm rác. Xe đi lần lượt từng điểm trong một ca 480 phút. Hết ca thì điểm nào chưa tới coi như bỏ sót ngày đó.
- Thời gian ở mỗi điểm = `phut_boc` (thời gian bốc rác tại điểm) × hệ số rác. Mô hình tự cộng thêm thời gian chạy từ điểm này sang điểm kia, lấy trong `phuong.csv`.
- Xe lớn bốc nhanh hơn, bằng 0,7 thời gian của xe nhỏ.
- Phường không có rác thì xe chỉ chạy qua, không mất thời gian bốc.
- Ba phương án: một xe nhỏ, hai xe nhỏ, một xe lớn.
- Kịch bản Tết: lượng rác bằng 1,6 lần ngày thường, nên thời gian bốc cũng bằng 1,6 lần.
- Chương trình chọn phương án có chi phí mỗi ngày thấp nhất cho từng phường.
- `phut_boc` đặt 14 phút, lấy từ sổ tài xế (`so_tai_xe.csv`).
