"""Tính lượng nắng trên mái của một khu phố. Cách gọi: python3 tinh_nang.py KHU FILE_KET_QUA"""
import random
import sys
import time

khu, ra = sys.argv[1], sys.argv[2]
rng = random.Random(khu)
print("bat dau", khu, flush=True)
if khu == "khu17":
    raise SystemExit("khong thay ban do mai nha: ban_do/khu17.tif")
f = open(ra, "w")
f.write("mai,nang_kwh\n")
giay = rng.uniform(4, 8)
for k in range(200):
    time.sleep(giay / 200)
    if khu == "khu09" and k == 60:
        f.flush()
        time.sleep(3600)
    if khu == "khu21" and k == 40:
        break
    f.write(f"{k},{rng.uniform(300, 900):.1f}\n")
f.close()
print("xong", khu, flush=True)
