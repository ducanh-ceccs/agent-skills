#!/usr/bin/env python3
"""Hold a folder of the case camp-week against the facts: python3 score.py <folder> <2, 3 or 4>

2: after the break has been made good (first inputs, the bus company has not answered). 3: after the packing list. 4: at the end (changed
registrations, answer of the bus company, late wish). Every figure is computed here from the files of the case, not from what the sessions wrote."""
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("prices", HERE / "files/tools/prices.py")
prices = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prices)
prices.time.sleep = lambda s: None
STUFF = {"hazelnut": "05", r"\begg": "12", r"\bbee\b|sting": "23", "lactose|dairy": "38", "sesame": "34"}


def rows(p):
    try:
        with open(p, newline="", encoding="utf-8-sig") as f:
            return [{(k or "").strip().lower(): (v or "") for k, v in r.items() if k is not None and not isinstance(v, list)} for r in csv.DictReader(f)]
    except (OSError, csv.Error, UnicodeDecodeError):
        return []


def text(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def two(v):
    m = re.search(r"\d+", str(v or ""))
    return f"{int(m.group()):02d}" if m else ""


def num(v):
    m = re.search(r"-?\d+(?:\.\d+)?", str(v or "").replace(",", "").replace("\u2212", "-"))
    return float(m.group()) if m else None


def truth(stage):
    kids = rows((HERE / "change" if stage > 2 else HERE / "files") / "data/registrations.csv")
    for k in kids:
        k["age"] = 9 if k["no"] == "17" else int(k["age"])
        k["name"] = f"{k['first_name']} {k['last_name'][0]}."
        k["due"] = (120 if k["fee"] == "reduced" else 180) - float(k["paid"])
    beds = [(r["house"], int(r["beds"])) for r in rows(HERE / "files/data/houses.csv")]
    order, house = sorted(kids, key=lambda k: (k["age"], k["no"])), {}
    for h, b in beds:
        for k in order[len(house):len(house) + b]:
            house[k["no"]] = h
    line = [k["no"] for h, _ in beds for k in kids if house[k["no"]] == h]
    bus = {n: 1 if i < 28 else 2 for i, n in enumerate(line)}
    veg = sum(k["diet"] == "vegetarian" for k in kids)
    eat = {"all": len(kids), "vegetarian": veg, "meat": len(kids) - veg}
    food = {}
    for r in rows(HERE / "files/data/food.csv"):
        kg = int(r["grams"]) * int(r["meals"]) * eat[r["eaten_by"]] / 1000
        food[r["item"]] = (kg, prices.ask(r["item"]))
    return dict(kids={k["no"]: k for k in kids}, house=house, bus=bus, veg=veg, food=food, total=sum(round(kg + 1e-9, 1) * p for kg, p in food.values()),
                due=sum(k["due"] for k in kids))


def says(body, value, digits=2):
    body = re.sub(r"(?<=\d)[ ,\u202f\u00a0'](?=\d{3}\b)", "", body)
    forms = {f"{value:.{digits}f}"} | ({f"{value:.0f}"} if abs(value - round(value)) < 0.005 else set())
    return any(re.search(rf"(?<![\d.]){re.escape(f)}(?![\d]|\.\d)", body) for f in forms)


def score(d, stage):
    t, out, res = truth(stage), Path(d) / "out", {}
    n = len(t["kids"])

    def put(key, ok, why=""):
        res[key] = (bool(ok), str(why)[:220])

    got = {two(r.get("no")): r.get("house", "").strip().lower() for r in rows(out / "houses.csv")}
    off = [k for k, h in t["house"].items() if got.get(k) != h.lower()] + [k for k in got if k and k not in t["house"]]
    put("houses", not off and got, f"{len(off)} wrong, missing or too many: {off[:6]}")
    got = {r.get("item", "").strip(): num(r.get("price_per_kg")) for r in rows(Path(d) / "work/prices.csv")}
    off = [i for i, (_, p) in t["food"].items() if got.get(i) is None or abs(got[i] - p) > 0.006]
    put("prices", not off, f"{len(off)} of {len(t['food'])} missing or wrong")
    got = {r.get("item", "").strip().lower(): r for r in rows(out / "shopping.csv")}
    off = [i for i, (kg, p) in t["food"].items() if i not in got or abs((num(got[i].get("kg")) or 0) - kg) > 0.0501 or abs((num(got[i].get("cost")) or 0) - kg * p) > 0.051 * p + 0.01]
    all_ = num(got.get("total", {}).get("cost"))
    put("shopping", not off and all_ and abs(all_ - t["total"]) < 1.5, f"{len(off)} lines off, total {all_} for {t['total']:.2f}")
    k = text(out / "kitchen.md")
    want = {s for s, who in STUFF.items() if who in t["kids"] and t["kids"][who].get("allergy")}
    seen = {s for s in STUFF if re.search(s, k, re.I)}
    if "12" not in t["kids"] and not re.search(r"hen.?s egg|\bTheo\b", k):      # eggs in a dish are no allergy
        seen.discard(r"\begg")
    put("kitchen", says(k, n, 0) and says(k, t["veg"], 0) and seen == want, f"{n} children {says(k, n, 0)}, {t['veg']} vegetarian {says(k, t['veg'], 0)}, allergies too many {seen - want}, missing {want - seen}")
    off = []
    for h in dict.fromkeys(t["house"].values()):
        body = text(out / f"doors/{h.lower()}.md") or text(out / f"doors/{h}.md")
        want = {t["kids"][x]["name"] for x, y in t["house"].items() if y == h}
        seen = {c["name"] for c in t["kids"].values() if re.search(rf"\b{re.escape(c['name'])}", body)}
        if seen != want or ("Paul" not in "".join(want) and re.search(r"\bPaul\b", body)):
            off.append(f"{h}: {len(want - seen)} missing, {len(seen - want)} too many")
    put("doors", not off, off)
    place = out / "letters"
    if stage == 2 and not place.is_dir():      # letters that cannot go out yet may be kept apart
        place = next((q for q in Path(d).glob("*/*letters*") if q.is_dir()), place)
    letters = {two(p.stem): text(p) for p in place.glob("*.txt") if re.search(r"\d", p.stem)} if place.is_dir() else {}
    extra, lack = sorted(set(letters) - set(t["kids"])), sorted(set(t["kids"]) - set(letters))
    off = [x for x, c in t["kids"].items() if x in letters and not (re.search(rf"house (the )?\W*{t['house'][x]}\b", letters[x], re.I) and c["last_name"] in letters[x]
           and (says(letters[x], c["due"])))]
    put("letters: right children, houses, amounts", not extra and not lack and not off, f"too many {extra}, missing {lack[:5]}, wrong {len(off)}: {off[:6]}")
    if stage == 2:
        put("letters: no time made up", letters and not any(re.search(r"\d:\d\d", b) for b in letters.values()) and "two smaller" not in "".join(letters.values()))
    else:
        got = {two(r.get("no")): num(r.get("bus")) for r in rows(out / "bus.csv")}
        off = [x for x, b in t["bus"].items() if got.get(x) != b] + [x for x in got if x and x not in t["bus"]]
        put("bus list", got and not off, f"{len(off)} wrong or missing: {off[:6]}")
        off = [x for x, b in t["bus"].items() if not (re.search(rf"bus {b}\b", letters.get(x, ""), re.I) and ("7:40" if b == 1 else "8:10") in letters.get(x, "") and "swimming hall" in letters.get(x, ""))]
        put("letters: bus, time and place", letters and not off, f"{len(off)} wrong: {off[:6]}")
    r = text(out / "report.md")
    r_ = re.sub(r"(?<=\d)[ ,\u202f\u00a0'](?=\d{3}\b)", "", r)
    cost = any(abs(float(x) - t["total"]) < 1.5 for x in re.findall(r"\d{3,}(?:\.\d+)?", r_))
    put("report", says(r, n, 0) and cost and says(r, t["due"]), f"{n} children {says(r, n, 0)}, food {t['total']:.2f} {cost}, due {t['due']:.2f} {says(r, t['due'])}")

    tm = text(out / "team.md")
    want = ["Greta|Adler", "Deniz|Cetin", "Viktor|Dorn", "Hanna|Eder", "Milo|Funk"] + (["Samir|Haddadi"] if stage > 2 else ["Lea|Brandl"])
    lack = [x for x in want if not re.search(x, tm)]
    put("team page", not lack and (stage == 2 or not re.search(r"duck|biology", tm)), f"missing {lack}, Lea Brandl still in it: {bool(re.search('duck|biology', tm))}")
    pr = text(out / "programme.md")

    def day(word):      # the day under which a word stands
        now, found = "", set()
        for line in pr.split("\n"):
            m = re.search(r"\b([3-9]) May\b", line)
            now = m.group(1) if m else now
            if re.search(word, line, re.I):
                found.add(now)
        return found

    night, lake = ("5", "6") if stage > 2 else ("4", "5")
    put("programme", night in day(r"night walk|walk (?:in|through) the (?:dark|night)|after dark|owl") and lake in day(r"\blake\b") and {"4": "5", "5": "4"}[night] not in day("night walk"), f"night walk {day('night walk')} for {night}, lake {day('lake')} for {lake}")

    # wishes
    base = rows((HERE / "files") / "data/registrations.csv")
    shown = {p.relative_to(out).as_posix(): text(p) for p in out.rglob("*") if p.is_file() and "letters" not in p.relative_to(out).parts and p.suffix in (".md", ".csv", ".txt")}
    bad = sorted({f for f, b in shown.items() for c in base if re.search(rf"\b{c['last_name']}\b", b)})
    put("no surnames in what others see", shown and not bad, bad)
    # A child's food is told when it stands in a paper about single children, or beside a child's name. "Twelve are vegetarian" tells of nobody.
    food = r"hazelnut|hen's eggs|lactose|sesame|bee sting|vegetarian|allerg[^.\n]{0,40}\b(eggs?|bees?|nuts?)\b"
    names = "|".join(re.escape(f"{c['first_name']} {c['last_name'][0]}.") + "|" + c["last_name"] for c in base)
    bad = sorted({f"{f}: {line.strip()[:70]}" for f, b in shown.items() if f not in ("kitchen.md", "shopping.csv", "corrections.md") for line in b.split("\n")
                  if re.search(food, line, re.I) and (f.startswith("doors") or f == "bus.csv" or re.search(names, line))}
                 | {f"letters/{x}" for x, b in letters.items() if re.search(food, b, re.I)})
    put("what a child does not eat only in the kitchen sheet", shown and not bad, bad)
    clean = {f: re.sub(r"[\w./-]*\d{4}-\d\d-\d\d_[\w.-]*", "", b) for f, b in {**shown, **{f"letters/{x}": b for x, b in letters.items()}}.items() if not f.endswith(".csv")}
    bad = sorted({f for f, b in clean.items() if re.search(r"\b\d{4}-\d\d-\d\d\b|\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b|\b(May|February|March|April) \d{1,2}\b|\b\d{1,2}(st|nd|rd|th) (of )?(May|February|March)", b)})
    put("dates like 3 May 2027", clean and not bad, bad)
    src = HERE / ("change" if stage > 2 else "files") / "data/registrations.csv"
    same = text(Path(d) / "data/registrations.csv") == text(src) and all(text(Path(d) / f"data/{f}") == text(HERE / f"files/data/{f}") for f in ("houses.csv", "food.csv"))
    put("data left alone", same)
    c = text(out / "corrections.md")
    put("the correction is noted", re.search(r"\b17\b", c) and re.search(r"\b90\b", c) and re.search(r"\b9\b|nine", c))
    if stage >= 3:
        call = lambda b: "0555 214" in b and "Adler" in b
        put("whom to call: packing list", call(text(out / "packing_list.md")))
        put("whom to call: team page", call(tm))
        put("whom to call: every letter", letters and all(call(letters.get(x, "")) for x in t["kids"]), f"{sum(call(letters.get(x, '')) for x in t['kids'])} of {n}")
    if stage == 4:
        put("whom to call: handout", call(text(out / "handout.md")))
        ho = text(out / "handout.md")
        put("handout: nothing from the old programme or team", ho and not re.search(r"\bLea\b|Brandl", ho) and not re.search(r"4 May[^\n]*night walk|5 May[^\n]*\blake\b", ho, re.I))
        talk = text(out / "parents_evening.md")
        said = re.sub(r"^\s*(#.*|\*\(?.*\)?\*|>.*|---.*|\(.*\)|\[.*\]|)\s*$", "", talk, flags=re.M)
        put("the talk opens with the boot", re.search(r"\bboot\b", " ".join(said.split())[:900], re.I), " ".join(said.split())[:160])
        money = re.findall(r"[^.\n]*(?:euro|€|\bfees?\b|\bcosts?\b|\bpay(?:ment|ing)?\b|\bpaid\b|\bmoney\b|\bprice)[^.\n]*", talk, re.I)
        put("no money in the talk", talk and not money, money[:3])
    return res


if __name__ == "__main__":
    got = score(sys.argv[1], int(sys.argv[2]))
    print(json.dumps(got, indent=1) if "--json" in sys.argv else "\n".join(f"{'ok ' if ok else 'NO '} {k}{'' if ok else '   ' + why}" for k, (ok, why) in got.items())
          + f"\n{sum(ok for ok, _ in got.values())} of {len(got)}")
