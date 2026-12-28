#!/usr/bin/env python3
"""Tests for blind_test.py. Run: python3 test_blind_test.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).with_name("blind_test.py")


def run(*args):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def moment(n, **more):
    return {"id": f"m{n}", "kind": "newsletter", "before": ["write the autumn issue"], "reply": "Here is the draft with four photographs of the garden.",
            "reaction": f"why are there four pictures of one hedge number {n}", "point": "too many photographs of the same thing", **more}


class BlindTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)
        (self.d / "lessons.md").write_text("One picture for one point.")

    def pack(self, moments, *more):
        (self.d / "m.json").write_text(json.dumps(moments))
        return run("pack", self.d / "m.json", "--lessons", self.d / "lessons.md", "--out", self.d / "trial", *more)

    def test_refuses_what_would_spoil_the_test(self):
        for bad, word in ((moment(1, point=""), "no point"),
                          (moment(1, before=["why are there four pictures of one hedge number 1"]), "shows in the visible part")):
            code, out = self.pack([bad, moment(2)])
            self.assertEqual(code, 1)
            self.assertIn(word, out)
            self.assertFalse((self.d / "trial").exists())
        (self.d / "lessons.md").write_text("They said: why are there four pictures of one hedge number 1")
        self.assertIn("the lessons quote", self.pack([moment(1)])[1])

    def test_lets_an_echo_of_the_reply_through(self):
        m = moment(1, reply="The draft has four photographs of the garden and the old gate, all taken in May.",
                   reaction="four photographs of the garden and the old gate, but what about the new shed that everybody helped to build in June and that the chairman wants to thank them for")
        self.assertEqual(self.pack([m])[0], 0)

    def test_whole_chain(self):
        code, out = self.pack([moment(i) for i in range(1, 5)], "--reps", "2")
        self.assertEqual(code, 0, out)
        t = self.d / "trial"
        for arm in ("with_1", "with_2", "without_1", "without_2"):
            shown = "".join(p.read_text() for p in (t / arm / "moments").glob("*.md"))
            self.assertNotIn("hedge", shown)
            self.assertEqual((t / arm / "lessons.md").exists(), arm.startswith("with_"))
        self.assertEqual(run("sheet", t)[0], 1)
        for arm in ("with_1", "with_2", "without_1", "without_2"):
            (t / arm / "predictions.json").write_text(json.dumps({f"{i:02d}": {"main": f"guess {arm[-1]}"} for i in range(1, 5)}))
        self.assertEqual(run("sheet", t)[0], 0)
        self.assertNotIn("without", (t / "sheet.md").read_text())
        self.assertIn("Not scored", run("result", t)[1])
        letters, scores = json.loads((t / "letters.json").read_text()), {}
        want = {"01": (2, 0), "02": (0, 2), "03": (2, 2), "04": (1, 0)}      # (with, without)
        for k, v in letters.items():
            scores[k] = {L: want[k][arm.startswith("without")] for L, arm in v.items()}
        (t / "scores.json").write_text(json.dumps(scores))
        code, out = run("result", t)
        self.assertEqual(code, 0)
        self.assertIn("with the lessons 4 of 8, without 4 of 8", out)
        blocks = [b for b in out.split("\n\n") if "):" in b]
        for start, k in (("Hit more often", "01"), ("Hit less often", "02"), ("Hit just as often", "03"), ("Never hit", "04")):
            block = next(b for b in blocks if b.startswith(start))
            self.assertIn(f"  {k} with", block)
        self.assertIn("does not separate", out)

    def test_finds_reactions_in_both_kinds_of_log(self):
        long = "This is the draft you asked for. " * 12
        claude = [{"type": "user", "timestamp": "2026-03-01T08:00:00Z", "message": {"content": "write the notice"}},
                  {"type": "assistant", "timestamp": "2026-03-01T08:01:00Z", "message": {"content": [{"type": "text", "text": long}]}},
                  {"type": "user", "timestamp": "2026-03-01T08:01:30Z", "message": {"content": [{"type": "tool_result", "content": "x"}]}},
                  {"type": "user", "timestamp": "2026-03-01T08:01:40Z", "message": {"content": "<system-note>finished</system-note>"}},
                  # Sent by another agent, by the front end and by a clock, and written into the log like typed messages.
                  {"type": "user", "timestamp": "2026-03-01T08:01:45Z", "message": {"content": '[Harbour Desk: the agent in thread "tides" sent this message, not the user.]\n\nThe notice is too long.'}},
                  {"type": "assistant", "timestamp": "2026-03-01T08:01:50Z", "message": {"content": [{"type": "text", "text": long}]}},
                  {"type": "user", "timestamp": "2026-03-01T08:01:52Z", "message": {"content": 'Delegated task "count gulls" [completed] in child thread t1:\nThere are 40.'}},
                  {"type": "user", "timestamp": "2026-03-01T08:01:54Z", "turnOrigin": "scheduled", "message": {"content": "check the buoys"}},
                  {"type": "user", "timestamp": "2026-03-01T08:02:00Z", "message": {"content": "the hours are missing"}},
                  {"type": "assistant", "timestamp": "2026-03-01T08:03:00Z", "message": {"content": [{"type": "text", "text": "Added."}]}},
                  {"type": "user", "timestamp": "2026-03-01T08:04:00Z", "message": {"content": "fine"}}]
        codex = [{"type": "response_item", "timestamp": "2026-03-02T08:00:00Z", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "# AGENTS.md instructions"}]}},
                 {"type": "response_item", "timestamp": "2026-03-02T08:01:00Z", "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": long}]}},
                 {"type": "response_item", "timestamp": "2026-03-02T08:02:00Z", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "who is going to read all of this before nine"}]}}]
        logs = self.d / "logs"
        logs.mkdir()
        for name, rows in (("a", claude), ("b", codex)):
            (logs / f"{name}.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\nnot json\n")
        code, out = run("find", logs, "--out", self.d / "found.json")
        self.assertEqual(code, 0, out)
        found = json.loads((self.d / "found.json").read_text())
        self.assertEqual([m["reaction"] for m in found], ["the hours are missing", "who is going to read all of this before nine"])
        self.assertEqual(found[0]["before"], ["write the notice"])
        (self.d / "notes.md").write_text('They once said "who is going to read all of this before nine".')
        run("find", logs, "--out", self.d / "fewer.json", "--skip-quoted-in", self.d / "notes.md")
        self.assertEqual(len(json.loads((self.d / "fewer.json").read_text())), 1)
        # The file may hold points written by hand by now, so a second search does not write over it.
        (self.d / "found.json").write_text("my points")
        code, out = run("find", logs, "--out", self.d / "found.json")
        self.assertEqual((code, (self.d / "found.json").read_text()), (1, "my points"), out)
        code, out = run("find", logs, "--out", self.d / "y.json", "--grep", "(")
        self.assertEqual((code, "Traceback" in out), (2, False), out)

    def test_many_sessions_and_odd_answers(self):
        # With seven sessions an arm two of the fourteen once got no letter and dropped out unseen.
        code, out = self.pack([moment(1), moment(2)], "--reps", "7")
        self.assertEqual(code, 0, out)
        t = self.d / "trial"
        arms = [p for p in t.iterdir() if p.is_dir()]
        for arm in arms:
            (arm / "predictions.json").write_text(json.dumps({"01": {"main": "a"}, "02": {"main": "b"}}))
        (arms[0] / "predictions.json").write_text(json.dumps({"01": "only a sentence", "02": {"main": "b"}}))
        code, out = run("sheet", t)
        self.assertEqual(code, 1, out)
        self.assertIn(f"{arms[0].name}: no prediction for 01", out)
        (arms[0] / "predictions.json").write_text(json.dumps(["a", "b"]))
        self.assertIn("no prediction for 01", run("sheet", t)[1])
        (arms[0] / "predictions.json").write_text(json.dumps({"01": {"main": "a"}, "02": {"main": "b"}}))
        self.assertEqual(run("sheet", t)[0], 0)
        self.assertEqual(len(json.loads((t / "scores.json").read_text())["01"]), 14)

    def test_what_cannot_be_packed(self):
        for reps in ("0", "14"):
            code, out = self.pack([moment(1)], "--reps", reps)
            self.assertEqual(code, 2, out)
        code, out = self.pack({"m1": moment(1)})
        self.assertEqual((code, "Traceback" in out), (2, False), out)

    def test_missing_file(self):
        self.assertEqual(run("find", self.d / "nowhere", "--out", self.d / "x.json")[0], 2)
        self.assertEqual(run("result", self.d)[0], 2)


if __name__ == "__main__":
    done = unittest.main(exit=False).result
    if done.wasSuccessful():
        print("all checks passed")
    sys.exit(not done.wasSuccessful())
