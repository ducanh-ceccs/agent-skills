"""Tỉ lệ ngày nóng theo tầng. Dùng: python tinh_ngay_nong.py"""
import csv
from collections import defaultdict

NGUONG = 33.0        # độ C
BO_LOP = {9}         # lớp 9 sửa mái giữa tháng

nong, tong = defaultdict(int), defaultdict(int)
for r in csv.DictReader(open("../du_lieu/nhiet_do_lop.csv")):
    if int(r["lop"]) in BO_LOP:
        continue
    tong[r["tang"]] += 1
    nong[r["tang"]] += float(r["nhiet_do_trua"]) >= NGUONG
with open("../ket_qua/ngay_nong_theo_tang.csv", "w") as f:
    f.write("tang,ti_le\n")
    for t in sorted(tong):
        f.write(f"{t},{100 * nong[t] / tong[t]:.0f}\n")
