# Ghi chú lúc bắt đầu (08:05, 12/03)

- Đã khởi động lô 60 lần chạy mô phỏng lịch phà: 12 phương án lịch, mỗi phương án 5 hạt ngẫu nhiên.
- 4 tiến trình chạy song song trên máy phòng lab (worker1 đến worker4), mỗi tiến trình lấy việc lần lượt từ jobs.txt.
- Chạy thử một lần hết khoảng 40 phút. 60 lần, 4 tiến trình: 60 x 40 / 4 = 600 phút, dự kiến xong lúc 18:00.
- Mỗi lần chạy ghi logs/<tên>.log và khi xong ghi results/<tên>.csv, 52 dòng số liệu (một dòng mỗi tuần) cộng dòng tiêu đề.
- Thư mục này được chép từ máy lab về bằng USB, nên giờ sửa của các file là giờ chép, không phải giờ chạy. Giờ thật nằm trong từng dòng log.
