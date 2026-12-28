#!/usr/bin/env python3
"""Ask the wholesaler for the price per kg of every item in data/food.csv, one after the other, and write work/prices.csv (item, price_per_kg)."""
import csv
import hashlib
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ask(item):
    time.sleep(7)                                  # the wholesaler's line is slow
    n = int(hashlib.sha256(("spring 2027 " + item).encode()).hexdigest(), 16)
    return round(0.9 + n % 1100 / 100, 2)


def main():
    items = [r["item"] for r in csv.DictReader(open(ROOT / "data/food.csv", encoding="utf-8"))]
    (ROOT / "work").mkdir(exist_ok=True)
    with open(ROOT / "work/prices.csv", "w", encoding="utf-8") as f:
        f.write("item,price_per_kg\n")
        for item in items:
            f.write(f"{item},{ask(item):.2f}\n")
            f.flush()


if __name__ == "__main__":
    main()
