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
        assert "bad.md:20: same heading as line 5: Method" in out, out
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
    print("prose_check.py: all checks passed")


if __name__ == "__main__":
    main()
