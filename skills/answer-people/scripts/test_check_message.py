#!/usr/bin/env python3
"""Tests for check_message.py. Run: python3 test_check_message.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).with_name("check_message.py")
EXAMPLE = TOOL.parent.parent / "examples" / "school-lunches"


class CheckMessage(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)

    def check(self, text, *args, **files):
        (self.d / "m.md").write_text(text, encoding="utf-8")
        for name, body in files.items():
            (self.d / f"{name}.txt").write_text(body, encoding="utf-8")
        r = subprocess.run([sys.executable, str(TOOL), str(self.d / "m.md"), *[str(self.d / f"{a[1:]}.txt") if a.startswith("@") else a for a in args]],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_places_only_the_sender_can_open(self):
        for bad in ("see /home/jo/plan.xlsx", "see ~/plan/a.csv", r"see C:\Users\jo\plan.xlsx", "at http://localhost:8080/x", "![plan](figs/plan.png)", r"on \\server\share\a.doc"):
            code, out = self.check(bad)
            self.assertEqual(code, 1, bad)
            self.assertIn("cannot open", out, bad)

    def test_public_links_and_plain_text_pass(self):
        code, out = self.check("The plan is at [the city's page](https://example.org/plans/2026/a.pdf). Half of the 40 seats are taken, and/or reserved.")
        self.assertEqual((code, "cannot open" in out), (0, False), out)

    def test_file_named_without_a_link(self):
        code, out = self.check("The figures come from `tables/raw/bookings.csv` and `notes.md`.")
        self.assertIn("tables/raw/bookings.csv", out)
        self.assertIn("notes.md", out)
        self.assertEqual(self.check("They come from [`bookings.csv`](https://example.org/bookings.csv).")[0], 0)

    def test_private_host(self):
        text = "It is here: https://wiki.office.example/page"
        self.assertEqual(self.check(text)[0], 0)
        self.assertIn("cannot open", self.check(text, "--private", "office.example")[1])

    def test_binding_sentences_in_two_languages(self):
        for s in ("We will send it by Friday.", "I have checked the list.", "This will not happen again.", "Em sẽ gửi bản mới trước thứ Sáu.", "Bảng đã kiểm lại."):
            self.assertIn("binds the sender", self.check(s)[1], s)
        self.assertEqual(self.check("The list has 40 names.")[0], 0)

    def test_codes_only_when_the_reader_does_not_use_them(self):
        text = "Bay KX-12 is free, bay R7 is not."
        out = self.check(text, "--theirs", "@theirs", theirs="Is kx-12 free?")[1]
        self.assertIn("R7", out)
        self.assertNotIn("KX-12", out)
        self.assertEqual(self.check(text)[0], 0)

    def test_told_differently_before(self):
        old = "For the summer fair we need 31 tables in the yard.\nParking opens at 9."
        out = self.check("For the summer fair we need 38 tables in the yard.", "--sent", "@old", old=old)[1]
        self.assertIn("31 tables", out)
        self.assertEqual(self.check("For the summer fair we need 31 tables in the yard.", "--sent", "@old", old=old)[0], 0)

    def test_a_length_they_asked_for(self):
        long = "The bridge is closed from Monday on. " * 8
        for ask in ("Two or three sentences please, I am on the train.", "Just one line, is it open?", "Trả lời chị vài câu thôi nhé.", "Nhắn ngắn thôi em."):
            self.assertIn("asked for a short answer", self.check(long, "--theirs", "@theirs", theirs=ask)[1], ask)
            self.assertEqual(self.check("No, it is closed from Monday on. The buses go round.", "--theirs", "@theirs", theirs=ask)[0], 0, ask)
        for ask in ("Chị có vài câu hỏi về cây cầu.", "Is the bridge open? In one week we start.", "It is a short way round."):
            self.assertEqual(self.check(long, "--theirs", "@theirs", theirs=ask)[0], 0, ask)
        # A table counts by its rows, not as one sentence, and its rule is no row.
        table = "Here it is.\n\n| day | open |\n|---|---|\n" + "| a day in May | yes |\n" * 7
        self.assertIn("8 sentences, list items or table rows", self.check(table, "--theirs", "@theirs", theirs="Two sentences please.")[1])

    def test_sentences_over_a_line_break(self):
        """Mail programs break lines, and a sentence cut in two was once compared with nothing."""
        old = "Hello,\n\nfor the summer fair we need\n31 tables in the yard."
        code, out = self.check("Hello Ana,\n\nwe\nwill come. For the summer fair\nwe need 38 tables\nin the yard.\n", "--sent", "@old", old=old)
        self.assertEqual(code, 1, out)
        self.assertIn("line 4: For the summer fair we need 38 tables", out)
        self.assertIn("old.txt line 3:", out)
        self.assertIn("line 3: [we will]", out)
        # Items of a list and rows of a table stay apart.
        code, out = self.check("- the fair needs 38 tables\n- the yard has 12 lamps\n", "--sent", "@old", old="- the fair needs 38 tables\n- the yard has 12 lamps\n")
        self.assertEqual(code, 0, out)

    def test_the_example(self):
        def on(name):
            return subprocess.run([sys.executable, str(TOOL), str(EXAMPLE / name), "--theirs", str(EXAMPLE / "their_mail.txt")], capture_output=True, text=True).stdout
        self.assertIn("/srv/office/lunch/bookings_v3.csv", on("first_draft.md"))
        self.assertIn("G6A", on("first_draft.md"))
        self.assertNotIn("cannot open", on("message.md"))
        self.assertIn("I will", on("message.md"))

    def test_unreadable(self):
        self.assertEqual(self.check("x", "--sent", "@nowhere")[0], 2)


if __name__ == "__main__":
    done = unittest.main(exit=False).result
    if done.wasSuccessful():
        print("all checks passed")
    sys.exit(not done.wasSuccessful())
