#!/usr/bin/env python3
"""Checks of prose_check.py on an invented report. Run: python3 test_prose_check.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).with_name("prose_check.py")
DASH = "\u2014"
BAD = f"""# Air sensors at eight schools

The sensors ran for three months {DASH} from March to May.

### Method

Readings are daily means; see [the note](notes/method.md) and ![map](map.png) and <https://example.org/a{DASH}b>.
The code uses `a {DASH} b` on purpose. Threshold: TBD.

| School | Days above | Share |
|---|---|---|
| North | 12 | 13 % |
| South | 7 |
| East | N/A | 4 \\| 5 % |

```
x = "{DASH} TODO in code is left alone"
```

## Method

Short.
"""
GOOD = """# Air sensors at eight schools

The sensors ran for three months, from March to May.

## Method

Readings are daily means. See [the note](note.md) and [the standard](https://example.org/s#part).

| School | Days above |
|---|---|
| North | 12 |
"""


def run(*args, cwd):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "bad.md").write_text(BAD)
        (d / "good.md").write_text(GOOD)
        (d / "note.md").write_text("x\n")
        (d / "map.png").write_text("x")

        code, out = run("bad.md", cwd=d)
        assert code == 1, out
        assert out.count("not wanted") == 1 and "bad.md:3: not wanted" in out, out      # code span, address and code block are left alone
        assert "bad.md:5: heading jumps from level 1 to 3" in out, out
        assert "link to a file that is not there: notes/method.md" in out and "map.png" not in out.split("words by section")[0], out
        assert "bad.md:8: placeholder left: TBD" in out and "bad.md:14: placeholder left: N/A" in out, out
        assert "bad.md:13: table row has 2 cells, the header has 3" in out and "bad.md:14: table row" not in out, out   # an escaped bar is not a cell
        assert "bad.md:20: same heading as line 5, under the same parent heading: Method" in out, out
        assert "TODO" not in out.split("words by section")[0], out

        code, out = run("good.md", cwd=d)
        assert code == 0 and "nothing found" in out, out
        code, out = run("good.md", "--max-words", "5", cwd=d)
        assert code == 1 and "section has" in out, out

        (d / "house.json").write_text(json.dumps({"banned": [";"], "banned_regex": [r"\bvery\b"], "placeholders": ["to be confirmed"]}))
        (d / "own.md").write_text("# T\n\nIt is very late; the date is to be confirmed. TBD is fine here.\n")
        code, out = run("own.md", "--rules", "house.json", cwd=d)
        assert code == 1 and out.count("not wanted") == 2 and "to be confirmed" in out and "placeholder left: TBD" not in out, out

        code, out = run("bad.md", "--section", "method", cwd=d)
        assert code == 0 and out.startswith("### Method") and "## Method" not in out.split("\n", 1)[1] and "| North |" in out, out
        code, out = run("bad.md", "--section", "nowhere", cwd=d)
        assert code == 1, out
        code, out = run("missing.md", cwd=d)
        assert code == 2, out

        def check(name, text, *args):
            (d / name).write_text(text, encoding="utf-8")
            return run(name, *args, cwd=d)

        # A long dash in an HTML comment or in the front matter is not prose; a leftover there is still named.
        code, out = check("meta.md", "---\ntitle: Bus \u2014 lines\nstatus: TBD\n---\n# Lines\n\n<!-- made by a tool \u2014 do not edit\nTODO check -->\nText.\n")
        assert code == 1 and "not wanted" not in out, out
        assert "meta.md:3: placeholder left in the front matter: TBD" in out and "meta.md:8: placeholder left in an HTML comment: TODO" in out, out
        # A heading without text is named as such, not as a twin of the other empty ones.
        code, out = check("empty_head.md", "# Lines\n\n## \n\ntext\n\n## \n\ntext\n")
        assert out.count(": heading without text") == 2 and "same heading" not in out, out
        # The same heading under two parents is told apart from the same heading twice under one.
        code, out = check("twins.md", "# North\n\n## Method\n\nx\n\n# South\n\n## Method\n\nx\n\n## Method\n\nx\n")
        assert "twins.md:9: same heading as line 3, under another parent heading: Method" in out, out
        assert "twins.md:13: same heading as line 9, under the same parent heading" in out, out
        code, out = check("twins2.md", "# North\n\n## Method\n\nx\n\n## Method\n\nx\n")
        assert "twins2.md:7: same heading as line 3, under the same parent heading: Method" in out, out
        # A bar inside a formula or an escaped dollar sign is not a cell border; a real extra cell still is.
        code, out = check("cells.md", "| a | b |\n|---|---|\n| $p|q$ | 1 |\n| costs \\$5 | and \\$6 |\n| $5 | or $6 |\n| one | two | three |\n")
        assert out.count("table row has") == 1 and "cells.md:6: table row has 3 cells, the header has 2" in out, out
        code, out = check("dashes.md", "| a | b | c |\n|---|---|\n| 1 | 2 | 3 |\n")
        assert "dashes.md:2: the line of dashes under the table header has 2 cells, the header has 3" in out, out
        # A fence of four marks is not closed by a fence of three inside it.
        code, out = check("fence.md", "# Lines\n\n````md\n```\n# inside \u2014 TBD\n```\n````\n\nText.\n")
        assert code == 0, out
        # Links in angle brackets, reference definitions and HTML sources are checked too.
        code, out = check("links.md", "# L\n\n![m](<no such/map one.png>) and [r]\n\n[r]: no_such_ref.md\n<img src=\"no_such.png\">\n")
        assert out.count("link to a file that is not there") == 3, out
        # A heading underlined with === is a heading: it is counted, and --section finds it.
        code, out = check("under.md", "Stops\n=====\n\nten words here\n\nFares\n-----\n\ntwo words\n")
        assert "       3  Stops" in out and "       2  Fares" in out, out
        code, out = run("under.md", "--section", "fares", cwd=d)
        assert code == 0 and out.startswith("Fares\n-----") and "Stops" not in out, out
        # --section takes the exact heading before one that only contains the text, and refuses to guess between several.
        (d / "sec.md").write_text("# Method\n\na\n\n# Methods in detail\n\nb\n\n# Results one\n\nc\n\n# Results two\n\nd\n", encoding="utf-8")
        code, out = run("sec.md", "--section", "method", cwd=d)
        assert code == 0 and out.strip() == "# Method\n\na", out
        code, out = run("sec.md", "--section", "results", cwd=d)
        assert code == 1 and "2 headings fit 'results', so none was printed" in out and "line 9: # Results one" in out, out
        # An empty file is a finding, not a clean result.
        code, out = check("void.md", "\n")
        assert code == 1 and "the file has no text" in out, out
    print("prose_check.py: all checks passed")


if __name__ == "__main__":
    main()
