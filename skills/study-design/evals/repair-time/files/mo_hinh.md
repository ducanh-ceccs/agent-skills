# Mô hình mạng cấp nước, bản 0.6

Mạng 512 km ống, chủ yếu ống gang và nhựa, lắp từ 1985 tới 2015. Mỗi ngày bốc thăm xem đoạn nào vỡ, rồi tính bao nhiêu hộ mất nước và trong bao lâu.

| Tham số | Nghĩa trong mô hình | Giá trị |
|---|---|---|
| `report_delay` | từ lúc vỡ tới lúc có người báo | 2 giờ (đường dây nóng của công ty nước, 2023) |
| `mobilise` | từ lúc báo tới lúc đội thợ có mặt, gồm chờ xe, xin phép đào đường, chờ sang ngày làm việc | 14 giờ (sổ điều động 2023, 211 vụ) |
| `repair_time` | từ lúc đội thợ có mặt tới lúc nước chảy lại; đoạn ống bị khoá trong khoảng này | chưa có |
| `break_rate` | số lần vỡ trên 100 km ống mỗi năm, ống từ 100 mm trở lên | chưa có |

Thời gian một hộ mất nước = `report_delay` + `mobilise` + `repair_time`.

Mục đích: xem nên thay ống ở khu nào trước.

## Chạy thử với giá trị tạm

| `repair_time` (giờ) | `break_rate` | Giờ mất nước mỗi hộ mỗi năm | Ba khu nên thay ống trước |
|---|---|---|---|
| 3 | 15 | 1,9 | Cảng, Chợ Cũ, Bắc Sông |
| 6 | 15 | 2,2 | Cảng, Chợ Cũ, Bắc Sông |
| 12 | 15 | 2,8 | Cảng, Chợ Cũ, Bắc Sông |
| 6 | 8 | 1,2 | Cảng, Chợ Cũ, Bắc Sông |
| 6 | 30 | 4,4 | Cảng, Chợ Cũ, Bắc Sông |
