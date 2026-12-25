#!/usr/bin/env python3
"""Tests of talk_time.py: python3 test_talk_time.py"""
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import talk_time as t  # noqa: E402

TMP = Path(tempfile.mkdtemp())


def run(text: str, *args: str) -> tuple[int, str]:
    f = TMP / "sheet.md"
    f.write_bytes(text.encode("utf-8"))
    r = subprocess.run([sys.executable, "-B", str(HERE / "talk_time.py"), str(f), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def check(name: str, ok: bool, seen: object = "") -> None:
    if not ok:
        print(f"FAILED {name}\n{seen}")
        raise SystemExit(1)


# minutes in a heading
for head, want in {
    "2 The count, 3 min, room 2 min": (3.0, 2.0),
    "2 Kết quả đếm, 1,5 phút, bàn 2 phút": (1.5, 2.0),
    "Opening (1:30 min)": (1.5, 0.0),
    "10:05-10:08 The count": (3.0, 0.0),
    "10:05-10:10 The count, room 2 min": (3.0, 2.0),
    "Questions 4 min": (0.0, 4.0),
    "3 maps of 2 towns": (None, 0.0),
    "The 20 minimum cases": (None, 0.0),
    "Step 4: 23:58-00:03": (5.0, 0.0),
}.items():
    check(head, t.minutes(head) == want, (head, t.minutes(head), want))

# what counts as spoken
sheet = "# Talk\n\n## 1 Opening, 1 min\nOpen: page 2\n\n> one two three [point at the map] four\n\nIf asked: five six seven\n- also not this\n\n### If asked\n> not counted at all\n\n## 2 End, 1 min\n> [five](http://x.org/a b) six\n"
s = t.steps(sheet)
check("two steps", [x["title"] for x in s] == ["1 Opening, 1 min", "2 End, 1 min"], s)
check("directions and asides left out", [t.count(x["text"], "en") for x in s][0] == 4, s)
check("a heading below a step belongs to it", len(t.steps("## 1 A, 1 min\n> a\n### Detail\n> b\n## Extra\n> c\n")) == 2)
check("fenced text left out", len(t.steps("```\n## 1 A, 1 min\n> a b\n```\n## 2 B, 1 min\n> a\n")) == 1)

# words, figures, languages
check("figures are spoken", t.count("1,250 people", "en") == 7 and t.count("87 %", "vi") == 5, (t.count("1,250 people", "en"), t.count("87 %", "vi")))
check("don't is one word", t.count("we don't know", "en") == 3)
viet = "Hôm nay em trình bày kết quả đếm xe ở ba ngã tư của phường mình"
check("language", t.language(viet) == "vi" and t.language("Today we show the counts at three crossings") == "en")
check("one syllable, one word", t.count(viet, "vi") == 16, t.count(viet, "vi"))
code, out = run(unicodedata.normalize("NFD", f"## 1 Mở đầu, 1 phút\n> {viet}\n"))
check("decomposed letters", code == 0 and "Vietnamese" in out and " 16 " in out, out)

# the verdicts
words = lambda n: "> " + "word " * n + "\n"
code, out = run("## 1 A, 1 min\n" + words(300), "--rate", "100")
check("too long", "too long: 1 A" in out and "3:00 of speech for 1:00" in out, out)
code, out = run("## 1 A, 1 min\n" + words(140))
check("only fast", "fits only at a fast pace" in out, out)
code, out = run("## 1 A, 8 min\n" + words(100) + "## 2 B, 2 min, room 3 min\n" + words(200), "--slot", "50", "--rate", "100")
check("without words", "7:00 without words: 1 A" in out and "without words: 2 B" not in out, out)
check("slot", "37:00 of the slot belong to no step" in out and "words for 3:00 in a slot of 50:00" in out, out)
code, out = run("## 1 A, 8 min\n" + words(800) + "## 2 B, 4 min\n" + words(400), "--slot", "10", "--rate", "100")
check("over the slot", "add up to 12:00, and the slot is 10:00" in out, out)
code, out = run("## 1 A, 1 min\r\n> one two\r\n\r\n## 2 No minutes\r\n> three\r\n", "--rate", "60")
check("windows line ends", code == 0 and "  3  " in out.split("all")[0].splitlines()[-1], out)

check("one heading without minutes", "no minutes in the heading: 2 No minutes" in out, out)
code, out = run("## A\n> one\n## B\n> two\n")
check("no heading with minutes", out.count("no minutes in") == 1 and "in any heading" in out, out)

# measured speed
said = TMP / "said.txt"
said.write_text("word " * 260, encoding="utf-8")
code, out = run("## 1 A, 2 min\n" + words(260), "--sample", str(said), "--sample-minutes", "2")
check("measured", "130 words a minute (measured on 260 words in 2 min)" in out and "2:00" in out, out)

# misuse is said, not guessed
check("no spoken line", run("## 1 A, 1 min\nplain text\n")[0] == 2)
check("no file", subprocess.run([sys.executable, "-B", str(HERE / "talk_time.py"), str(TMP / "none.md")], capture_output=True).returncode == 2)
check("half a sample", run("## 1 A, 1 min\n> a\n", "--sample", str(said))[0] == 2)
check("rate 0", run("## 1 A, 1 min\n> a\n", "--rate", "0")[0] == 2)

print("all checks passed")
