"""Tests for consistency.py: python3 test_consistency.py
Every fault below is an invented miniature of one met in a real draft."""
import contextlib
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consistency  # noqa: E402

GOOD = """# Shade and sleep

## Abstract
We compared 15 wards. Patients slept 41 minutes longer under blinds.

## 1. Introduction
Sleep is short in hospital wards.

## 2. Results
Patients in the 15 wards slept 41.3 minutes longer under blinds (Fig. 1, Table 1).

Figure 1. Sleep by ward.

Table 1. Sleep by ward and week.

| Ward | Minutes |
|---|---|
| A | 41.3 |

## 3. Conclusion
Blinds added 41 minutes of sleep.
"""


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def run_on(self, text, *args, name="paper.md", more=None):
        files = []
        for n, content in {name: text, **(more or {})}.items():
            (self.dir / n).write_text(content, encoding="utf-8")
            files.append(str(self.dir / n))
        return self.call(files + list(args))

    def call(self, argv):
        out, err, old = io.StringIO(), io.StringIO(), sys.argv
        sys.argv = ["consistency.py", *argv]
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                status = consistency.main()
        except SystemExit as e:
            status = e.code
        finally:
            sys.argv = old
        return status, out.getvalue() + err.getvalue()

    def test_a_paper_that_agrees_is_quiet(self):
        status, out = self.run_on(GOOD)
        self.assertEqual(status, 0, out)
        self.assertIn("nothing found", out)

    def test_counts_that_drifted(self):
        status, out = self.run_on(GOOD.replace("in the 15 wards", "in the seventeen wards"), "--only", "counts")
        self.assertEqual(status, 1)
        self.assertIn("ward: ", out)
        self.assertIn(">>15 wards<<", out)
        self.assertIn(">>seventeen wards<<", out)

    def test_hyphenated_count(self):
        _, out = self.run_on("The seven-layer mask was used.\n\nThe mask has 6 layers in total.\n", "--only", "counts")
        self.assertIn("layer: ", out)

    def test_a_part_is_no_drifted_count(self):
        status, out = self.run_on("We tried 15 models. The top 13 models were close. In 2030 wards change, in 2040 wards do not.", "--only", "counts")
        self.assertEqual(status, 0, out)

    def test_headline_number_from_an_earlier_version(self):
        status, out = self.run_on(GOOD.replace("Patients slept 41 minutes", "Patients slept 38.4 % longer, that is 44 minutes"), "--only", "headline")
        self.assertEqual(status, 1)
        self.assertIn("38.4 % stands in the abstract and nowhere else", out)
        self.assertIn("44 stands in the abstract", out)

    def test_headline_accepts_rounding_and_shares_and_tables(self):
        text = GOOD.replace("Patients slept 41 minutes", "In 46 % of 1,200 nights patients slept 41 minutes")
        status, out = self.run_on(text, "--only", "headline", more={"t.csv": "ward,share,nights\nA,0.46,1204\n"})
        self.assertEqual(status, 0, out)

    def test_headline_only_in_the_supplement(self):
        _, out = self.run_on(GOOD.replace("We compared 15 wards.", "We compared 15 wards with 62.5 % women."), "--only", "headline", more={"si.md": "Women were 62.5 % of all patients."})
        self.assertIn("only in si.md beside it", out)

    def test_range_is_not_a_negative_number(self):
        _, out = self.run_on(GOOD.replace("We compared", "Between 22.3%-29.2% woke up. We compared"), "--only", "headline")
        self.assertIn("29.2 % stands", out)
        self.assertNotIn("-29.2 %", out)

    def test_digits(self):
        _, out = self.run_on("The harvest target of 139 kg was met.\n\nThe harvest target of 139.1 kg was met late.\n", "--only", "digits")
        self.assertIn("139 kg (1 time), 139.1 kg (1 time)", out)

    def test_digits_of_unlike_things(self):
        status, out = self.run_on("The last 15 % served as test set.\n\nModel error reached 15.3 % in winter.\n", "--only", "digits")
        self.assertEqual(status, 0, out)

    def test_abbreviations(self):
        text = ("The MAPE fell. The mean absolute percentage error (MAPE) is common.\n\nThe World Health Survey (WHS) ended.\n\n"
                "The ZQR was read twice. Effective dose capacity (EDC) and equivalent dose capacity (EDC) and the EDC.\n\n"
                "An analysis of variance (ANOVA) was run and the ANOVA was clear.\n\n(ADD A NUMBER HERE)\n")
        _, out = self.run_on(text, "--only", "abbreviations")
        self.assertIn("MAPE is used before it is written out", out)
        self.assertIn("WHS is written out and then never used", out)
        self.assertIn("ZQR (1 time)", out)
        self.assertIn("EDC is written out in different words", out)
        self.assertNotIn("ANOVA", out)

    def test_abstract_is_read_alone(self):
        _, out = self.run_on(GOOD.replace("We compared", "TST rose. We compared").replace("Sleep is short", "Total sleep time (TST) is short, and TST matters"), "--only", "abbreviations")
        self.assertIn("never written out (paper.md, abstract)", out)
        self.assertNotIn("never written out (paper.md)", out)

    def test_two_spellings(self):
        _, out = self.run_on("The data set was modelled. The dataset was modeled. A re-use of the reuse rule.\n", "--only", "names")
        for pair in ("modelled (1) and modeled (1)", "dataset (1) and data set (1)", "re-use (1) and reuse (1)"):
            self.assertIn(pair, out)

    def test_names_given(self):
        _, out = self.run_on("The study area is flat. The study region has two lakes.\n", "--only", "names", "--names", "study area|study region")
        self.assertIn("study area: 1, at paper.md:1", out)
        f = str(self.dir / "paper.md")  # two groups after one --names, and the file last
        _, out = self.call(["--names", "study area|study region", "lake|pond", f, "--only", "names"])
        self.assertIn("names given: lake|pond", out)
        self.assertIn("study region: 1", out)
        self.assertEqual(self.call(["--names", "a|b"])[0], 2)

    def test_figures_in_text(self):
        text = "## A. One\nSee Fig. 3 and Fig. 1.\n\nFigure 1. A map.\n\nFigure 3. A line.\n\nTable 1. Values.\n\n## C. Two\nTable 4 lists them.\n"
        _, out = self.run_on(text, "--only", "figures")
        self.assertIn("no sentence mentions table 1", out)
        self.assertIn("table 4 is mentioned, and no caption", out)
        self.assertIn("figure 1 is mentioned for the first time after figure 3", out)
        self.assertIn("none numbered 2", out)
        self.assertIn("heading C follows A", out)

    def test_leftovers(self):
        _, out = self.run_on("As shown [CITE] in Fig. XX the value is ___.\n", "--only", "leftovers")
        self.assertIn("[leftovers]: 3", out)

    def test_repeats(self):
        s = "The mean stayed low for the wards that were chosen first, at a third of the usual cost."
        _, out = self.run_on(f"{s}\n\nOther words here.\n\n{s}\n", "--only", "repeats")
        self.assertIn("18 words in", out)

    def test_latex(self):
        tex = ("\\documentclass{article}\n\\begin{document}\n\\begin{abstract}\nWe saw 12.5\\% loss in 15 towns.\n\\end{abstract}\n\\section{Results}\n"
               "% 15 towns in a comment\nLoss was 11.9\\% in \\textbf{16 towns} (Fig.~\\ref{b}). See \\ref{gone}.\n"
               "\\begin{figure}\\caption{Loss.}\\label{a}\\end{figure}\n\\begin{figure}\\caption{Gain.}\\label{b}\\end{figure}\n"
               "\\input{more}\n\\end{document}\n")
        _, out = self.run_on(tex, name="main.tex")
        self.assertIn("12.5 % stands in the abstract", out)
        self.assertIn("town: ", out)
        self.assertIn("no sentence points to this figure (a)", out)
        self.assertIn("\\ref to gone", out)
        self.assertIn("asks for more, which was not found", out)
        self.assertIn("main.tex:8", out)

    def docx(self, name, paragraphs):
        w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        body = "".join(f'<w:p>{"<w:pPr><w:pStyle w:val=%r/></w:pPr>" % s if s else ""}{x}</w:p>' for s, x in paragraphs).replace("'", '"')
        with zipfile.ZipFile(self.dir / name, "w") as z:
            z.writestr("word/document.xml", f'<w:document xmlns:w="{w}"><w:body>{body}</w:body></w:document>')
            z.writestr("word/styles.xml", f'<w:styles xmlns:w="{w}"><w:style w:styleId="H1"><w:name w:val="heading 1"/></w:style></w:styles>')
        return str(self.dir / name)

    def test_docx(self):
        run = lambda t: f"<w:r><w:t>{t}</w:t></w:r>"
        f = self.docx("d.docx", [("H1", run("Abstract")), ("", run("We asked 24 cooks.")), ("H1", run("Results")),
                                 ("", run("The 22 cooks agreed.") + "<w:del><w:r><w:delText>All 24 cooks.</w:delText></w:r></w:del>")])
        _, out = self.call([f, "--only", "counts,headline"])
        self.assertIn("cook: ", out)
        self.assertIn("24 stands in the abstract", out)

    def test_vietnamese_with_decimal_comma(self):
        text = ("# Tóm tắt\nChúng tôi khảo sát 24 bệnh viện, thời gian chờ giảm 12,5 %.\n\n# Kết quả\n"
                "Ở 22 bệnh viện, thời gian chờ được đo mỗi tuần, và giảm 12,5 %. Chỉ số chờ trung bình (CSC) và CSC cũ được so sánh.\n")
        _, out = self.run_on(text, "--decimal-comma")
        self.assertIn("bệnh viện: ", out)
        self.assertNotIn("12,5 % stands", out)
        self.assertNotIn("CSC (", out)

    def test_status_two(self):
        self.assertEqual(self.call([str(self.dir / "none.md")])[0], 2)
        (self.dir / "empty.md").write_text("")
        self.assertEqual(self.call([str(self.dir / "empty.md")])[0], 2)
        (self.dir / "old.md").write_bytes("Đo".encode("utf-16"))
        self.assertEqual(self.call([str(self.dir / "old.md")])[0], 2)


if __name__ == "__main__":
    good = unittest.main(exit=False).result.wasSuccessful()
    print("consistency.py: all checks passed" if good else "consistency.py: FAILED")
    sys.exit(not good)
