#!/usr/bin/env python3
"""Tests for transcript_gaps.py. Run: python3 test_transcript_gaps.py"""
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TALK = "we looked at the counts from the north door and nobody could say why they fell in March "


def run(notes: str, transcript: str, *extra: str):
    with tempfile.TemporaryDirectory() as d:
        n, t = Path(d, "notes.md"), Path(d, "transcript.txt")
        n.write_text(notes, encoding="utf-8")
        t.write_bytes(transcript if isinstance(transcript, bytes) else transcript.encode("utf-8"))
        r = subprocess.run([sys.executable, str(HERE / "transcript_gaps.py"), str(n), str(t), *extra], capture_output=True, text=True)
        assert sorted(p.name for p in Path(d).iterdir()) == ["notes.md", "transcript.txt"], "the script wrote something"
        return r.returncode, r.stdout, r.stderr


def lines(n: int) -> str:
    return "\n".join(f"A: {i} {TALK}" for i in range(1, n + 1))


class Gaps(unittest.TestCase):
    def test_a_missed_stretch_is_listed(self):
        code, out, _ = run("- north door [1]-[10]\n- leaflet [21-30]", lines(30))
        self.assertEqual(code, 1)
        self.assertIn("lines 11-20", out)
        self.assertNotIn("lines 1-", out)

    def test_nothing_left(self):
        code, out, _ = run("- all of it [1]\u2013[12], [13, 14, 15-20]", lines(20))
        self.assertEqual(code, 0, out)
        self.assertIn("100 %", out)

    def test_a_short_stretch_is_not_listed(self):
        # What counts as short follows the length of the meeting: forty words are a request in ten minutes and a breath in two hours.
        self.assertEqual(run("- [1]-[10] and [13]-[20]", lines(20))[0], 1)
        code, out, _ = run("\n".join(f"- [{a}]-[{a + 9}]" for a in range(1, 500, 10) if a != 11) + "\n- [13]-[20]", lines(500))
        self.assertEqual(code, 0, out)
        self.assertEqual(run("- [1]-[10] and [13]-[20]", lines(20), "--min-words", "80")[0], 0)

    def test_a_wide_range_does_not_count_as_read(self):
        code, out, _ = run("- the whole talk [1]-[60]\n- one point [5]", lines(60))
        self.assertEqual(code, 1)
        self.assertIn("too wide to count as read closely: 1-60", out)
        self.assertIn("mostly in a wide range", out)

    def test_place_outside_the_transcript(self):
        out = run("- a [3]\n- b [412]", lines(20))[1]
        self.assertIn("outside the transcript, so wrong or meant for another file: 412", out)

    def test_ignored_on_purpose(self):
        code, out, _ = run("- a [1]-[10]", lines(20), "--ignore", "11-20")
        self.assertEqual(code, 0, out)
        self.assertIn("left out on purpose", out)

    def test_paragraph_numbers(self):
        spaced = "\n\n".join(lines(20).split("\n"))
        self.assertEqual(run("- a [1]-[20]", spaced, "--by", "paragraphs")[0], 0)
        self.assertEqual(run("- a [1]-[20]", spaced)[0], 1)

    def test_pieces_of_a_long_paragraph(self):
        self.assertEqual(run("- a [1.2]-[20.1]", lines(20))[0], 0)

    def test_show_prints_the_text(self):
        out = run("- a [1]-[10]", lines(20), "--show", "1")[1]
        self.assertIn("--- lines 11-20", out)
        self.assertIn("\n15  A: 15 we looked", out)

    def test_need_lists_decisions_without_a_place(self):
        notes = ("# Notes\n## Decided\n- keep the north door open until June [4]\n- buy a second counter for the hall\n"
                 "- the counter:\n  - goes to the hall in May [6]\n## Talk\n- the coffee machine was too loud\n"
                 "**To do**\n| Task | Who |\n|---|---|\n| ask the printer for a price | Ann |\n")
        code, out, _ = run(notes, lines(8), "--need", "decided|to do", "--ignore", "1-8")
        self.assertEqual(code, 1)
        self.assertIn("items without a place under 'decided|to do': 2", out)
        self.assertIn(":4  buy a second counter", out)
        self.assertIn("ask the printer", out)
        self.assertNotIn("coffee", out)

    def test_times_in_captions(self):
        cues = "WEBVTT\n\n" + "\n\n".join(f"00:{m:02d}:00.000 --> 00:{m:02d}:50.000\n{TALK}{TALK}" for m in range(30))
        code, out, _ = run("- door [00:02:10]-[0:09:30]\n- leaflet [21:00]-[29:10]\n- count [0:00:30]", cues)
        self.assertEqual(code, 1)
        self.assertIn("counted by times", out)
        self.assertIn("0:11:00", out)
        self.assertEqual(out.count("\n  lines "), 1, out)

    def test_times_at_the_start_of_a_turn(self):
        talk = "\n".join(f"[{m}:00] Ann: {TALK}{TALK}" for m in range(20))
        self.assertEqual(run("- a [0:00]-[9:30]\n- b [10:00]-[19:00]", talk)[0], 0)

    def test_one_place_does_not_cover_a_long_turn(self):
        talk = f"[0:00:00] Ann: {TALK * 4}\n[0:00:30] Lan: {TALK * 35} so the hall closes in May {TALK * 15}\n[0:06:40] Ann: {TALK * 3}"
        code, out, _ = run("- opening [0:00:05]\n- numbers [0:00:30]\n- end [0:06:45]", talk, "--show", "1")
        self.assertEqual(code, 1, out)
        self.assertIn("lines 2-2, 0:01:", out)
        self.assertIn("so the hall closes in May", out)
        self.assertIn("A time covers 45 seconds on either side", out)
        self.assertEqual(run("- opening [0:00:05]\n- numbers [0:00:30]-[0:06:00]\n- end [0:06:45]", talk)[0], 0)
        self.assertEqual(run("- opening [0:00:05]\n- end [0:06:45]", talk)[0], 1)      # the turn starts within 45 seconds of a place

    def test_one_number_does_not_cover_a_long_line(self):
        talk = f"Ann: {TALK}\nLan: {TALK * 45}\nAnn: {TALK}"
        code, out, _ = run("- a [1]\n- b [2]\n- c [3]", talk)
        self.assertEqual(code, 1)
        self.assertIn("not counted as read to its end: line 2 (811 words)", out)
        self.assertEqual(run("- a [1]\n- b [2]\n- more [2.2]\n- last [2.3]\n- c [3]", talk)[0], 0)

    def test_the_dash_of_a_list_makes_no_range(self):
        self.assertIn("lines 4-13", run("- north door [3]\n- [14]-[20] leaflet [1, 2]", lines(20))[1])
        talk = "\n".join(f"[{m}:00] Ann: {TALK * 5}" for m in range(20))
        self.assertIn("lines 3-14, 0:02:", run("- north [1:30]\n- [14:00]-[19:30] leaflet\n- begin [0:10]", talk)[1])

    def test_round_brackets(self):
        talk = "\n".join(f"[{m}:00] Ann: {TALK}{TALK}" for m in range(20))
        for notes in ("- a (0:00)-(9:30)\n- b (10:00-19:00)", "- a [0:00-9:30, 10:00-19:00]"):
            self.assertEqual(run(notes, talk)[0], 0, notes)
        code, _, err = run("- a (3)\n- b (12-14)", talk)
        self.assertEqual(code, 2)
        self.assertIn("2 numbers in round brackets, such as (3), are not taken for places", err)

    def test_other_languages(self):
        talk = "\n".join("Ch\u1ecb Lan: n\u0103m nay m\u00ecnh \u0111\u1ebfm l\u1ea1i s\u1ed1 ng\u01b0\u1eddi \u0111i qua c\u1eeda ph\u00eda b\u1eafc" for _ in range(20))
        self.assertIn("lines 6-20", run("- a [1]-[5]", talk)[1])

    def test_lines_are_counted_as_editors_count_them(self):
        talk = "\n".join(f"A: {i} {TALK}" + ("\u2028\x0c" + TALK if i <= 5 else "") for i in range(1, 31))      # marks that some exports put inside a line
        self.assertIn("lines 21-30", run("- a [1]-[20]", talk)[1])
        self.assertIn("lines 21-30", run("- a [1]-[20]", talk.replace("\n", "\r\n"))[1])

    def test_other_encodings_give_the_same(self):
        talk = "\n".join("Ch\u1ecb Lan: n\u0103m nay m\u00ecnh \u0111\u1ebfm l\u1ea1i s\u1ed1 ng\u01b0\u1eddi" for _ in range(20))
        first = run("- a [1]-[5]", talk)
        for other in (talk.encode("utf-16"), unicodedata.normalize("NFD", talk), "\ufeff" + talk):
            self.assertEqual(run("- a [1]-[5]", other), first)

    def test_nothing_in_the_transcript(self):
        code, _, err = run("- a [1]", "\n\n")
        self.assertEqual(code, 2)
        self.assertIn("holds no text", err)

    def test_cannot_run(self):
        self.assertEqual(run("- no place at all", lines(5))[0], 2)
        self.assertEqual(run("- a [0:10:00]", lines(5), "--by", "times")[0], 2)
        self.assertEqual(run("- a [1]", lines(5), "--ignore", "x")[0], 2)
        self.assertEqual(run("- a [1]", lines(5), "--need", "(")[0], 2)
        r = subprocess.run([sys.executable, str(HERE / "transcript_gaps.py"), "none.md", "none.txt"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    done = unittest.main(exit=False).result
    if not done.wasSuccessful():
        sys.exit(1)
    print("transcript_gaps.py: all checks passed" + (f", {len(done.skipped)} skipped" if done.skipped else ""))
