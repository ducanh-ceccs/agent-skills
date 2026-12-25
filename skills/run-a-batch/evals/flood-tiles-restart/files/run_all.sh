#!/bin/bash
# Bộ điều phối (chạy trên máy A). Đọc manifest.csv, giao từng ô cho một chỗ trống: 3 chỗ trên máy A, 3 chỗ trên máy B (qua ssh).
# Mỗi ô: tạo locks/<ô>.lock, chạy flood_tile.py, ghi results/<ô>.csv (dòng cuối '# end cells=N'), sửa manifest thành done, xoá lock.
#   ./run_all.sh              chạy mọi ô có status khác done (bỏ qua ô đang có lock)
#   ./run_all.sh --force      như trên nhưng xoá hết locks/ trước
#   ./run_all.sh --only FILE  chỉ chạy các ô liệt kê trong FILE (mỗi dòng một ô)
#   ./run_all.sh --slots A=3,B=3   số chỗ trên mỗi máy
python3 controller.py "$@"
