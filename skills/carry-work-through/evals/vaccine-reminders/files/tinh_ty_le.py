"""Tính tỉ lệ đến tiêm trước và sau khi nhắn tin, theo từng trạm.
Chạy: python3 tinh_ty_le.py   (đọc da_lam_sach/, ghi ket_qua/ty_le_den_theo_tram.csv)

Sửa 12/06 08:40: lịch hoãn mà đến trong 14 ngày không tính là vắng, nên mẫu số là den + vang.
Bản 11/06 dùng mẫu số là so_lich_hen.
"""
import csv, glob, os, time

TEN = {1: "An Hòa", 2: "Bến Đò", 3: "Cồn Dài", 4: "Đồng Xanh", 5: "Gò Mới", 6: "Hòa Lạc"}
dong = []
for p in sorted(glob.glob("da_lam_sach/tram_*.csv")):
    s = int(os.path.basename(p)[5:-4])
    r = list(csv.DictReader(open(p, encoding="utf-8")))
    if not r:
        continue
    def tl(co):
        den = sum(int(x["den_dung_hen"]) for x in r if x["co_nhan_tin"] == co)
        vang = sum(int(x["vang"]) for x in r if x["co_nhan_tin"] == co)
        return 100.0 * den / (den + vang)
    b, a = tl("khong"), tl("co")
    dong.append([s, TEN[s], f"{b:.1f}", f"{a:.1f}", f"{a - b:+.1f}", "den/(den+vang)", time.strftime("%d/%m %H:%M")])
os.makedirs("ket_qua", exist_ok=True)
with open("ket_qua/ty_le_den_theo_tram.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["tram", "ten", "truoc_pct", "sau_pct", "chenh_diem_pct", "cach_tinh", "luc_tinh"])
    w.writerows(dong)
