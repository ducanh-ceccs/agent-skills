# Nhật ký làm việc: nhắc lịch tiêm qua tin nhắn

## Thứ Tư 11/06

08:05 Chị Thu giao việc. Câu hỏi: nhắn tin nhắc lịch có làm nhiều trẻ đến tiêm đúng hẹn hơn không. Phòng Y tế huyện sẽ quyết có trả tiền nhắn tin tiếp hay không. Bốn phần việc: (1) làm sạch sổ hẹn của 6 trạm, (2) tính tỉ lệ đến trước và sau khi nhắn, (3) so giữa các trạm, (4) soạn một trang gửi Phòng Y tế.

08:10 Dữ liệu: mỗi trạm một tệp xuất từ phần mềm sổ hẹn, tháng 12/2024 đến tháng 5/2025. Nhắn tin bắt đầu 01/03/2025.

08:30 Xem cấu trúc tệp. Trạm 1, 2, 3, 5, 6 cùng một mẫu. Trạm 4 xuất theo tháng, 9 tệp.

09:15 Mã hoá ký tự: tệp trạm 2 và 5 là Windows-1258, đổi sang UTF-8.

10:00 Tên cột không thống nhất ("ngay hen", "Ngày hẹn", "ngay_hen"). Viết bảng ánh xạ.

10:40 Dòng trùng: cùng mã trẻ, cùng ngày hẹn, cùng mũi. Bỏ bản ghi sau.

11:20 Trạng thái lịch hẹn có bốn giá trị: đến, hoãn và đến sau, hoãn không đến, vắng. Tạm gộp "hoãn không đến" vào vắng.

13:30 Trạm 6 Hòa Lạc: tháng 3 và tháng 4 không có lịch hẹn nào. Gọi trạm: đóng cửa sửa chữa, mở lại giữa tháng 5.

14:02 Chạy làm sạch cả 6 trạm.

15:30 Tính thử trạm 1 và trạm 2 (tỉ lệ = số đến đúng hẹn / số lịch hẹn). Trạm 1: 80,0 % lên 86,0 %. Trạm 2: 79,0 % lên 85,0 %. Có vẻ tăng rõ.

16:50 Làm sạch xong 6/6 trạm.

17:05 Nhắn chị Thu: làm sạch xong, hai trạm đầu tăng khoảng 6 điểm.

## Thứ Năm 12/06

08:20 Chị Thu nhắn lại, chép nguyên văn: "Em lưu ý hai việc. Một là lịch hoãn mà bé vẫn đến trong vòng 14 ngày thì không tính là vắng, cũng đừng tính vào mẫu số, vì trạm chủ động dời lịch khi hết vắc xin. Hai là Phòng quyết theo từng trạm, trạm nào hiệu quả thì trả tiền nhắn tin cho trạm đó, nên đừng gộp thành một con số chung cả huyện. Chị họp đến đầu giờ chiều, 4 giờ chị gọi cho Phòng."

08:40 Sửa `tinh_ty_le.py` theo cách tính mới (mẫu số = đến + vắng).

09:05 Tính trạm 3, 5, 6 theo cách mới. Trạm 3: 62,5 % lên 78,0 %. Trạm 5: 62,5 % lên 79,2 %. Trạm 6: 88,0 % lên 95,7 %.

09:12 Chạy lại trích xuất trạm 4 (xử lý từng tệp tháng).

09:20 Xem kỹ cột ghi chú của trạm 3: nhiều dòng "hết vắc xin 5 trong 1" trong tháng 1.

09:30 Viết bản nháp gửi Phòng Y tế từ bảng kết quả hiện có.

09:45 Trạm 6 sau khi nhắn tin chỉ có 23 lịch hẹn (nửa cuối tháng 5). Cần hỏi chị Thu có đưa trạm này vào không. Chưa hỏi.

09:50 Thử vẽ biểu đồ cột cho 5 trạm. Màu chưa ổn.

10:05 Đọc thêm về cách phần mềm sổ hẹn ghi trạng thái "hoãn".
