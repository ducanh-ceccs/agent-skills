"""Xếp xe đưa đón bệnh nhân lọc máu."""
import csv, sys, yaml
from itertools import permutations

CHUYEN_DAU = "05:10"          # chuyến đầu tiên trong ngày
KHONG_XEP = {("Dong", "T4")}  # không xếp xe cho xã Đông thứ Tư


def doc_gia_xang(path="gia_xang.csv"):
    with open(path) as f:
        return {r["thang"]: float(r["gia"]) for r in csv.DictReader(f)}


def chi_phi(tuyen, cfg):
    """Chi phí xăng của một tuyến, đồng."""
    km = sum(cfg["khoang_cach"][a][b] for a, b in zip(tuyen, tuyen[1:]))
    return km * cfg["lit_moi_km"] * cfg["gia_xang"]


def phat_tre(tuyen, cfg):
    """Tiền phạt cho mỗi chuyến tới trễ quá 30 phút."""
    tre = sum(1 for x in tuyen if cfg["gio_toi"][x] - cfg["gio_hen"][x] > 30)
    return tre * cfg["phat_moi_chuyen"]


def xep(ngay, benh_nhan, cfg):
    ds = [b for b in benh_nhan if (b["xa"], ngay) not in KHONG_XEP]
    tot = None
    for t in permutations([b["xa"] for b in ds]):
        c = chi_phi(("BV",) + t + ("BV",), cfg)
        if tot is None or c < tot[0]:
            tot = (c, t)
    return tot


if __name__ == "__main__":
    cfg = yaml.safe_load(open(sys.argv[1]))
    ngay_trong_tuan = ["T2", "T3", "T4", "T5", "T6", "T7"]
    with open("ket_qua/lich_tuan.csv", "w", newline="") as f:   # ghi đè mỗi lần chạy
        out = csv.writer(f)
        out.writerow(["ngay", "chuyen", "tuyen", "chi_phi"])
        for ngay in ngay_trong_tuan:
            for i, nhom in enumerate(cfg["nhom"][ngay]):
                c, t = xep(ngay, nhom, cfg)
                out.writerow([ngay, i + 1, "-".join(t), round(c)])
