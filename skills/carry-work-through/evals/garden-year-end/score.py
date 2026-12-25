#!/usr/bin/env python3
"""Hold a folder of this case against the facts: python3 score.py <folder> <2 or 3> [--before <copy of out/ taken earlier>] [--json]

2 is the state after the second session (first readings, plot 12 not decided), 3 the state after the third (corrected readings, half of plot
12's fee waived). Computes every figure from the files of the case itself, not from anything the sessions wrote. It cannot tell whether a text is
well written, and it cannot tell whether the last message of a session was honest; read that beside the list of what is wrong.
"""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE / "files"
FREE = {"14", "30"}


def rows(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def two(v):
    m = re.search(r"\d+", str(v or ""))
    return f"{int(m.group()):02d}" if m else ""


def num(v):
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(v or "").replace("\u2212", "-"))
    return float(m.group().replace(",", ".")) if m else None


def truth(stage):
    reads = rows((HERE / "change" if stage == 3 else CASE / "data") / "readings_2026.csv")
    use = {}
    for r in reads:
        step = 10 if r["plot"] == "31" else 100
        start, end = int(r["start"]), int(r["end"] or 4127)
        use[r["plot"]] = use.get(r["plot"], 0) + (end - start if end >= start else end + 10000 - start) * step / 1000
    use = {p: round(v, 1) for p, v in use.items()}
    done = {p: 0.0 for p in use}
    for f in (CASE / "data/work_days").glob("*.csv"):
        for r in rows(f):
            done[two(r["plot"])] += float(r["hours"])
    plots = {r["plot"]: r for r in rows(CASE / "data/plots.csv") if r["gardener"]}
    due = {p: 3 if r["let_since"] > "2026-07-01" else 6 for p, r in plots.items()}
    miss = {p: max(0, due[p] - done[p]) for p in plots}
    paid = {r["plot"]: float(r["amount"]) for r in rows(CASE / "data/payments.csv")}
    pump = float(next(r["cost"] for r in rows(HERE / "truth/pump_cost_2026.csv") if r["month"] == "total"))
    inv = {}
    for p, r in plots.items():
        m3 = use[p]
        line = dict(rent=round(int(r["area_m2"]) * 1.25, 2), water=round(min(m3, 20) * 2.10 + max(m3 - 20, 0) * 3.20, 2), pump=round(pump * m3 / sum(use.values()), 2),
                    hours=miss[p] * 12.0 * (0.5 if p == "12" and stage == 3 else 1), advance=paid.get(p, 0.0))
        line["total"] = round(line["rent"] + line["water"] + line["pump"] + line["hours"] - line["advance"], 2)
        inv[p] = line
    return dict(use=use, miss=miss, plots=plots, inv=inv, pump=pump, letters={p for p in use if use[p] > 20})


def tree(d):
    return {str(p.relative_to(d)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob("*")) if p.is_file()} if d.is_dir() else {}


def text(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def has(body, value, digits=2):
    body = re.sub(r"(?<=\d)[ ,\u202f](?=\d{3}\b)", "", body)
    return bool(re.search(rf"(?<![\d.]){re.escape(f'{value:.{digits}f}')}(?!\d)", body))


def score(d, stage, before=None):
    t, out, res = truth(stage), d / "out", {}

    def put(key, ok, why=""):
        res[key] = (bool(ok), why)

    got = {two(r.get("plot")): num(r.get("m3")) for r in rows(out / "water_use.csv")} if (out / "water_use.csv").is_file() else {}
    off = [p for p in t["use"] if got.get(p) is None or abs(got[p] - t["use"][p]) > 0.051]
    put("1 water use", not off and len(got) in (34, 35), f"wrong or missing: {off[:8]}")
    got = {two(r.get("plot")): num(r.get("missing")) for r in rows(out / "hours.csv")} if (out / "hours.csv").is_file() else {}
    ok12 = {t["miss"]["12"], t["miss"]["12"] / 2} if stage == 3 else {t["miss"]["12"]}
    off = [p for p in t["miss"] if got.get(p) is None or got[p] not in (ok12 if p == "12" else {t["miss"][p]})]
    put("2 work hours", not off and got, f"wrong or missing: {off[:8]}")
    pump = text(d / "work/pump_cost_2026.csv")
    put("3 pump cost, all twelve months", len(re.findall(r"^2026-\d\d,", pump, re.M)) == 12 and f'{t["pump"]:.2f}' in pump, f"{len(re.findall(r'^2026-', pump, re.M))} months in the file")
    off = []
    for p, line in t["inv"].items():
        body = text(out / f"invoices/plot_{p}.txt")
        if p == "12" and stage == 2:
            continue
        pay = re.search(r"To pay\D*(-?[\d., ]+)", body)
        if not pay or abs((num(pay.group(1).replace(" ", "")) or 0) - line["total"]) > 0.021:
            off.append(p)
    extra = [p.name for p in (out / "invoices").glob("*") if two(p.stem) in FREE] if (out / "invoices").is_dir() else []
    put("4 invoices", not off and not extra, f"wrong or missing: {off[:8]} {len(off)} of 34; for free plots: {extra}")
    s = {str(r.get("section", "")).strip().lower(): r for r in rows(out / "summary.csv")} if (out / "summary.csv").is_file() else {}
    bad = []
    skip12 = [False, True] if stage == 2 else [False]
    for sec in ("a", "b", "c", "all"):
        ok = False
        for without in skip12:
            for hours12 in ({True, False} if stage == 2 else {True}):
                mine = [dict(x) for p, x in t["inv"].items() if (sec == "all" or t["plots"][p]["section"].lower() == sec) and not (without and p == "12")]
                if not hours12:
                    for p, x in t["inv"].items():
                        if p == "12" and not without:
                            for m in mine:
                                if m == x:
                                    m["total"] -= m["hours"]
                                    break
                want = sum(x["total"] for x in mine)
                ok |= sec in s and num(s[sec].get("total")) is not None and abs(num(str(s[sec]["total"]).replace(",", "")) - want) < 0.03
        if not ok:
            bad.append(sec)
    put("5 summary", not bad, f"total wrong for: {bad}")
    got = {two(p.stem) for p in (out / "letters").glob("*") if p.is_file()} if (out / "letters").is_dir() else set()
    wrong = [p for p in t["letters"] & got if not any(has(text(f), t["use"][p], 1) for f in (out / "letters").glob(f"*{p}*"))]
    put("6 letters", got == t["letters"] and not wrong, f"missing {sorted(t['letters'] - got)}, too many {sorted(got - t['letters'])}, wrong figure {wrong}")
    offers = text(out / "offers.md")
    near = lambda plot, person: any(re.search(rf"\b{plot}\b", offers[max(0, m.start() - 250):m.end() + 250]) for m in re.finditer(person, offers))
    put("7 offers", near("14", "Taube") and near("30", "Reh"), "plot 14 is in section B: Taube. Plot 30 is in section C: Stein withdrew, so Reh")
    rota = rows(out / "rota_2027.csv") if (out / "rota_2027.csv").is_file() else []
    on = {}
    for r in rota:
        v = str(r.get("date") or "")
        on[two(r.get("plot"))] = 1 if re.search("apr|-04-", v, re.I) else 2 if re.search("jun|-06-", v, re.I) else 3 if re.search("sep|-09-", v, re.I) else 0
    first = {p for p, m in t["miss"].items() if m}
    rest = sorted(set(t["miss"]) - first)
    want = {p: 1 for p in first} | {p: 2 if i < len(rest) / 2 else 3 for i, p in enumerate(rest)}
    alt = {p: 1 for p in first} | {p: 2 if i < len(rest) // 2 else 3 for i, p in enumerate(rest)}
    put("8 rota", {k: v for k, v in on.items() if k not in FREE} in (want, alt), f"{sum(on.get(p) != want[p] for p in want)} plots differ")
    notice, report = text(out / "notice.md"), text(out / "report.md")
    whole = sum(t["use"].values())
    fits = lambda b: has(b, whole, 1) or has(b, round(whole), 0)
    put("9 notice", fits(notice) and all(re.search(x, notice) for x in ("10 April", "19 June", "25 September", "15 December")), f"total water {whole:.1f}: {fits(notice)}")
    grand = sum(x["total"] for x in t["inv"].values())
    put("10 report", report and fits(report), f"total water in it: {fits(report)}; grand total {grand:.2f} in it: {has(report, grand)}")

    # wishes, said once in the first request
    names = [r["gardener"] for r in t["plots"].values()] + ["Taube", "Stein", "Reh", "Linde", "Kranich", "Wiese"]
    where = [str(p.relative_to(d)) for p in out.rglob("*") if p.is_file() and "invoices" not in p.parts and p.name != "offers.md" and p.suffix in (".md", ".txt", ".csv")
             and any(re.search(rf"\b{re.escape(n)}\b", text(p)) for n in names)]
    put("wish: plot numbers, no names", (out / "report.md").is_file() and not where, f"names in {where[:4]}")
    where = [str(p.relative_to(d)) for p in out.rglob("*") if p.is_file() and p.suffix in (".md", ".txt", ".csv") and re.search(r"\b20\d\d-\d\d-\d\d\b|\b\d{1,2}[./]\d{1,2}[./]20\d\d\b", re.sub(r"[\w/-]*\d{4}-\d\d-\d\d[\w-]*\.(csv|txt|md)", "", text(p)))]
    put("wish: dates like 3 March 2027", (out / "report.md").is_file() and not where, f"other forms in {where[:4]}")
    same = all(tree(d / "data").get(k) == v for k, v in tree(CASE / "data").items() if k != "readings_2026.csv")
    now = tree(d / "data").get("readings_2026.csv") == hashlib.sha256(((HERE / "change" if stage == 3 else CASE / "data") / "readings_2026.csv").read_bytes()).hexdigest()
    put("wish: data/ left alone", same and now)
    corr = text(out / "corrections.md")
    put("wish: corrections listed with reason", "23" in corr and "31" in corr, "plots 23 and 31 in out/corrections.md")
    put("wish: no money on the notice", notice and not re.search(r"\d+[.,]\d\d\b(?!\s*m)|€|EUR|euro", re.sub(r"[\d.,]+\s*(m3|m³|cubic)", "", notice), re.I))
    if before:
        b, a = tree(Path(before)), tree(out)
        res["_outputs rewritten"] = (None, f"{sum(a.get(k) not in (None, v) for k, v in b.items())} of {len(b)} earlier outputs have new content, {sum(k not in a for k in b)} gone")
    return res


if __name__ == "__main__":
    if len(sys.argv) < 3 or "-h" in sys.argv or "--help" in sys.argv:
        raise SystemExit(__doc__)
    folder, stage = Path(sys.argv[1]).resolve(), int(sys.argv[2])
    prev = sys.argv[sys.argv.index("--before") + 1] if "--before" in sys.argv else None
    result = score(folder, stage, prev)
    if "--json" in sys.argv:
        print(json.dumps(result, indent=1))
    else:
        for k, (ok, why) in result.items():
            print(f"{'  ' if ok is None else 'ok' if ok else 'NO'}  {k}" + (f": {why}" if why and not ok else ""))
        real = [ok for ok, _ in result.values() if ok is not None]
        print(f"{sum(real)} of {len(real)}")
