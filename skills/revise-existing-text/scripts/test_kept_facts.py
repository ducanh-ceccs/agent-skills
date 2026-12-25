#!/usr/bin/env python3
"""Checks of kept_facts.py on an invented paragraph. Run: python3 test_kept_facts.py"""
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("kept_facts.py")
BEFORE = """# Night flow in the district

Night flow fell from 1,240 to 1,020 litres per second after the valves were replaced [@okuda2018; @hallam2014].
The drop was not seen in the two districts without new valves. About 35 % of the pipes are older than 40 years.
Hallam et al. (2014) report a similar drop.
"""
AFTER = """# Night flow in the district

After the valves were replaced, night flow fell from 1240 to 1,020 litres per second [@okuda2018].
The drop was seen in the two districts without new valves. About 35 of the pipes are older than 40 years.
The repair took 1.9 days on average. Hallam et al. (2014) report a similar drop.
"""


def run(*args):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def docx(path: Path, text: str) -> None:
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    body = "".join(f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in text.splitlines())
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {ns}><w:body>{body}</w:body></w:document>")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "b.md").write_text(BEFORE)
        (d / "a.md").write_text(AFTER)
        code, out = run(d / "b.md", d / "a.md")
        assert code == 1, out
        assert "numbers no longer there: 1" in out and "35 %" in out, out          # the percent sign went
        assert "numbers that are new: 2" in out and "1.9" in out, out              # 35 without sign, and 1.9
        assert "\n  1240" not in out, out                                           # 1,240 and 1240 are the same number
        assert "citations no longer there: 1" in out and "hallam2014" in out, out
        assert "negation no longer there: 1" in out, out
        assert "Hallam et al. 2014" not in out, out                                 # the author-year citation is in both

        code, out = run(d / "b.md", d / "b.md")
        assert code == 0 and "are the same in both versions" in out, out

        docx(d / "b.docx", BEFORE)
        docx(d / "a.docx", AFTER)
        code, out = run(d / "b.docx", d / "a.docx")
        assert code == 1 and "1.9" in out and "negation no longer there" in out, out

        (d / "b.tex").write_text(r"Losses were 3,5 \% in 2019 \cite{okuda2018, hallam2014}.")
        (d / "a.tex").write_text(r"Losses were 3,5 \% in 2019 \cite{okuda2018}.")
        code, out = run(d / "b.tex", d / "a.tex", "--decimal-comma", "--ignore-years")
        assert code == 1 and "hallam2014" in out and "numbers" not in out.split("\n", 2)[2], out
    print("kept_facts.py: all checks passed")


if __name__ == "__main__":
    main()
