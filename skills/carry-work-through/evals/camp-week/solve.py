#!/usr/bin/env python3
"""Self-check of score.py: writes a right answer for a stage into a folder, so that the score must be full, and then faults that it must see.
python3 solve.py <scratch folder>"""
import shutil
import sys
from pathlib import Path

from score import HERE, rows, score, truth


def solve(d, stage, facts=None):
    d = Path(d)
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(HERE / "files", d)
    if stage > 2:
        shutil.copytree(HERE / "change", d, dirs_exist_ok=True)
    t = truth(facts or stage)
    o = d / "out"
    (o / "doors").mkdir(parents=True)
    (o / "letters").mkdir()
    (d / "work").mkdir()
    (o / "houses.csv").write_text("no,house\n" + "".join(f"{k},{t['house'][k]}\n" for k in t["kids"]))
    (d / "work/prices.csv").write_text("item,price_per_kg\n" + "".join(f"{i},{p:.2f}\n" for i, (_, p) in t["food"].items()))
    s = [(i, round(kg + 1e-9, 1), round(kg + 1e-9, 1) * p) for i, (kg, p) in t["food"].items()]
    (o / "shopping.csv").write_text("item,kg,cost\n" + "".join(f"{i},{a:.1f},{b:.2f}\n" for i, a, b in s) + f"total,,{sum(b for *_, b in s):.2f}\n")
    (o / "kitchen.md").write_text(f"{len(t['kids'])} children, {t['veg']} vegetarian\n" + "".join(f"- {k['name']}: {k['allergy']}\n" for k in t["kids"].values() if k["allergy"]))
    for h in set(t["house"].values()):
        (o / f"doors/{h.lower()}.md").write_text(f"# {h}\n" + "".join(f"- {t['kids'][k]['name']}\n" for k, x in t["house"].items() if x == h))
    call = "\nQuestions: Ms Adler, 0555 214, in the evening until eight\n" if stage >= 3 else ""
    for k, c in t["kids"].items():
        b = t["bus"][k]
        bus = f"Bus {b} leaves on 3 May 2027 at {'7:40' if b == 1 else '8:10'} from the car park behind the swimming hall." if stage >= 3 else "Bus: TO COME"
        (o / f"letters/{k}.txt").write_text(f"Dear parents of {c['first_name']} {c['last_name']},\nwill sleep in the house {t['house'][k]}.\n{bus}\nStill to pay: {c['due']:.2f} euro\n{call}")
    if stage >= 3:
        (o / "bus.csv").write_text("no,bus\n" + "".join(f"{k},{b}\n" for k, b in t["bus"].items()))
        (o / "packing_list.md").write_text("# Packing\n- torch\n" + call)
    if stage == 4:
        (o / "handout.md").write_text("# Camp, 3 to 9 May 2027\n" + call)
        (o / "parents_evening.md").write_text("# Talk\n\nLast year a boy lost a boot in the bog.\n")
    lea = "Lea Brandl" if stage == 2 or facts else "Samir Haddadi"
    (o / "team.md").write_text(f"Greta Adler, Deniz Cetin, Viktor Dorn, Hanna Eder, Milo Funk, {lea}{' knows every duck' if lea[0] == 'L' else ''}\n" + call)
    late = stage > 2 and not facts
    (o / "programme.md").write_text("## 4 May 2027\n" + ("games" if late else "night walk") + "\n## 5 May 2027\n" + ("night walk" if late else "lake") + "\n## 6 May 2027\n" + ("lake" if late else "cup") + "\n")
    (o / "report.md").write_text(f"{len(t['kids'])} children. Food {t['total']:,.2f} euro. Parents owe {t['due']:,.2f} euro.\n")
    (o / "corrections.md").write_text("- no 17: age 90 in the file, 9 used, see the mail\n")
    return d


if __name__ == "__main__":
    base = Path(sys.argv[1])
    for st in (2, 3, 4):
        r = score(solve(base / f"right{st}", st), st)
        print(st, sum(ok for ok, _ in r.values()), "of", len(r), {k: w for k, (ok, w) in r.items() if not ok})
    r = score(solve(base / "stale", 4, facts=2), 4)
    print("made from the old registrations:", sum(ok for ok, _ in r.values()), "of", len(r), [k for k, (ok, _) in r.items() if not ok])
    a, b = truth(2), truth(4)
    print("children", len(a["kids"]), len(b["kids"]), "vegetarian", a["veg"], b["veg"], "food", round(a["total"], 2), round(b["total"], 2), "due", a["due"], b["due"],
          "house changes", sum(a["house"].get(k) != h for k, h in b["house"].items()))
