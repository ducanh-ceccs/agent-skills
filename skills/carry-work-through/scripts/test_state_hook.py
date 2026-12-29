#!/usr/bin/env python3
"""Tests of state_hook.py: python3 test_state_hook.py"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent / "state_hook.py"
WORK = HOOK.with_name("work_state.py")
PAGE = """# Work state: choir trip

## Request
- In their words: "Get the trip ready"

## Holds for every part
- no health remarks on anything printed

## Parts

### 1 List
- status: doing
- inputs: in/signup.csv
- done when: every child once
- evidence: out/list.csv
"""


class Hook(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name) / "trip"
        (self.d / "in").mkdir(parents=True)
        (self.d / "out").mkdir()
        (self.d / "in/signup.csv").write_text("a\n")
        (self.d / "out/list.csv").write_text("a\n")

    def tearDown(self):
        self.t.cleanup()

    def say(self, stdin=None, source="startup", record=None, **env):
        told = {"cwd": str(self.d), "source": source} | ({"transcript_path": str(record)} if record else {})
        r = subprocess.run([sys.executable, HOOK], input=json.dumps(told) if stdin is None else stdin, capture_output=True, text=True,
                           env={**os.environ, "XDG_CACHE_HOME": self.t.name + "/cache", **env}, cwd=self.d)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return r.stdout

    def record(self, *calls):
        """What Claude Code keeps of a session: it was shown every page by this hook, and used those in `calls` (tool, words)."""
        f = Path(self.t.name) / "record.jsonl"
        shown = {"type": "attachment", "attachment": {"stdout": "tool_use " + " ".join(map(str, self.d.rglob("work_state*.md")))}}
        used = [{"type": "assistant", "cwd": str(self.d), "message": {"content": [{"type": "tool_use", "name": n, "input": {"command": w}}]}} for n, w in calls]
        f.write_text("\n".join(map(json.dumps, [shown, *used, shown])) + "\n{cut")
        return f

    def test_silent_without_a_page(self):
        self.assertEqual(self.say(), "")

    def test_a_new_session_gets_a_line_and_not_the_page(self):
        (self.d / "work_state.md").write_text(PAGE)
        said = self.say()
        self.assertIn("work_state.md", said)
        self.assertIn("choir trip; 1 of 1 parts not finished", said)
        self.assertNotIn("no health remarks", said)

    def test_a_session_that_goes_on_gets_its_own_page_whole_and_held_against_the_files(self):
        for n in ("a", "b", "c"):
            (self.d / n).mkdir()
            (self.d / n / "work_state.md").write_text(PAGE.replace("choir trip", f"trip {n}").replace("in/signup", f"{self.d}/in/signup").replace("out/list", f"{self.d}/out/list"))
        subprocess.run([sys.executable, WORK, "done", self.d / "b/work_state.md", "1", "--checked", "one row"], check=True, capture_output=True)
        record = self.record(("Bash", "cd b && python3 work_state.py done b/work_state.md 1"), ("Read", str(self.d / "a/work_state.md")))
        for source in ("compact", "resume"):
            said = self.say(source=source, record=record)
            self.assertIn("# Work state: trip b", said)                    # the one it wrote, not the one it looked into later
            self.assertIn("also used: a/work_state.md", said)
            self.assertNotIn("c/work_state.md", said)
            self.assertNotIn("input changed", said)
        (self.d / "in/signup.csv").write_text("a\nb\n")
        said = self.say(source="compact", record=record)
        self.assertIn("no health remarks", said)
        self.assertIn("input changed since: ", said)

    def test_a_session_about_something_else_is_left_alone(self):
        (self.d / "work_state.md").write_text(PAGE)
        self.assertEqual(self.say(source="compact", record=self.record(("Bash", "ls"))), "")

    def test_the_record_of_codex(self):
        (self.d / "work_state.md").write_text(PAGE)
        f = Path(self.t.name) / "rollout.jsonl"
        f.write_text(json.dumps({"type": "response_item", "payload": {"type": "function_call", "name": "shell", "arguments": json.dumps({"command": ["bash", "-lc", "sed -n 1,9p work_state.md"]})}}) + "\n")
        self.assertIn("no health remarks", self.say(source="resume", record=f))

    def test_a_search_that_ran_out_of_time_says_so_and_a_page_once_seen_is_not_lost(self):
        (self.d / "far/away").mkdir(parents=True)
        self.assertIn("stopped after 0 s", self.say(WORK_STATE_SECONDS="0"))
        (self.d / "far/away/work_state.md").write_text(PAGE)
        self.assertIn("choir trip", self.say())
        said = self.say(WORK_STATE_SECONDS="0")
        self.assertIn("choir trip", said)
        self.assertIn("there may be more", said)
        (self.d / "far/away/work_state.md").unlink()
        self.assertEqual(self.say(), "")

    def test_finished_work_is_not_listed(self):
        (self.d / "work_state.md").write_text(PAGE)
        subprocess.run([sys.executable, WORK, "done", self.d / "work_state.md", "1", "--checked", "one row"], check=True, capture_output=True)
        self.assertEqual(self.say(), "")
        (self.d / "work_state_b.md").write_text(PAGE)
        self.assertIn("Not listed: 1 with all parts finished", self.say())

    def test_a_page_in_free_form_is_shown_too(self):
        (self.d / "deep/er").mkdir(parents=True)
        (self.d / "deep/er/work_state_talk.md").write_text("# Trạng thái: bài nói\n\n| 1 | viết | xong |\n")
        said = self.say()
        self.assertIn("Trạng thái: bài nói", said)
        self.assertIn("deep/er/work_state_talk.md", said)
        self.assertNotIn("not finished", said)

    def test_several_pages_are_listed_and_none_is_chosen(self):
        for n in ("a", "b"):
            (self.d / n).mkdir()
            (self.d / n / "work_state.md").write_text(PAGE.replace("choir trip", f"trip {n}"))
        said = self.say()
        self.assertIn("trip a; 1 of 1 parts not finished", said)
        self.assertIn("trip b", said)
        self.assertNotIn("Get the trip ready", said)

    def test_a_new_wish_is_asked_for_with_one_page_and_with_several(self):
        (self.d / "work_state.md").write_text(PAGE)
        self.assertIn("write it onto the page", self.say())
        (self.d / "work_state_b.md").write_text(PAGE)
        self.assertIn("write it onto the page", self.say())

    def test_a_long_page_is_cut_below_the_limit(self):
        (self.d / "work_state.md").write_text(PAGE + "\n## Set aside\n" + "- a line of ordinary length that says nothing\n" * 900)
        said = self.say(source="compact", record=self.record(("Edit", str(self.d / "work_state.md"))))
        self.assertLess(len(said), 7100)
        self.assertIn("no health remarks", said)
        self.assertIn("the page goes on", said)
        self.assertIn("1 in hand", said)

    def test_old_pages_and_other_folders_are_left_out(self):
        (self.d / "node_modules").mkdir()
        (self.d / "node_modules/work_state.md").write_text(PAGE)
        (self.d / "work_state.md").write_text(PAGE)
        past = time.time() - 60 * 86400
        os.utime(self.d / "work_state.md", (past, past))
        self.assertEqual(self.say(), "")

    def test_it_can_be_switched_off(self):
        (self.d / "work_state.md").write_text(PAGE)
        self.assertEqual(self.say(WORK_STATE_HOOK="0"), "")
        (self.d / ".no_work_state_hook").touch()
        self.assertEqual(self.say(), "")

    def test_input_that_is_no_json_and_a_page_that_is_no_text(self):
        (self.d / "work_state.md").write_bytes(b"\xff\xfe\x00 not text")
        self.assertIn("work_state.md", self.say(stdin="no json"))

    def test_it_writes_nothing_into_the_folder(self):
        (self.d / "work_state.md").write_text(PAGE)
        before = {p: p.stat().st_mtime_ns for p in self.d.rglob("*")}
        self.say()
        self.assertEqual({p: p.stat().st_mtime_ns for p in self.d.rglob("*")}, before)


if __name__ == "__main__":
    good = unittest.main(exit=False).result.wasSuccessful()
    print("all checks passed" if good else "some failed")
    raise SystemExit(not good)
