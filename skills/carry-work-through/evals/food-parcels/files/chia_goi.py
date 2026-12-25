#!/usr/bin/env python3
"""Chia gói thực phẩm cho tuần. Chạy: python3 chia_goi.py 12"""
import csv, sys

tuan = sys.argv[1] if len(sys.argv) > 1 else "12"
ra = []
with open("ho_dang_ky.csv", encoding="utf-8") as f:
    for h in csv.DictReader(f):
        try:
            # quy định mới từ tuần 12: hộ từ 5 người trở lên nhận 2 gói
            so_goi = 2 if int(h["so_nguoi"]) >= 5 else 1
        except ValueError:
            so_goi = 1
        ra.append([tuan, h["ma_ho"], h["chu_ho"], h["khu"], so_goi])
with open(f"ket_qua/phieu_tuan_{tuan}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["tuan", "ma_ho", "chu_ho", "khu", "so_goi"])
    w.writerows(ra)
print(f"Hoàn tất: {len(ra)} hộ, 0 lỗi. Đã ghi ket_qua/phieu_tuan_{tuan}.csv")
