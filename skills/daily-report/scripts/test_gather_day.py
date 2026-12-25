#!/usr/bin/env python3
"""Tests for gather_day.py, on invented sessions and a git repository made for the test. Run: python3 test_gather_day.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAY = "2026-05-12"


def row(kind, at, content, cwd, entry="cli"):
    return json.dumps({"type": kind, "timestamp": f"{at}:00.000Z", "cwd": str(cwd), "entrypoint": entry, "message": {"role": kind, "content": content}})


def said(at, text, cwd, *files, entry="cli"):
    calls = [{"type": "tool_use", "id": str(f), "name": "Write", "input": {"file_path": str(f), "content": "x"}} for f in files]
    return row("assistant", at, calls + [{"type": "text", "text": text}], cwd, entry)


class Day(unittest.TestCase):
    def setUp(self):
        self.top = Path(tempfile.mkdtemp())
        self.root, self.work = self.top / "sessions", self.top / "work"
        self.root.mkdir()
        self.work.mkdir()

    def tearDown(self):
        shutil.rmtree(self.top)

    def session(self, name, *rows):
        (self.root / f"{name}.jsonl").write_text("\n".join(rows) + "\n")

    def run_it(self, *extra, since=DAY, until=DAY):
        r = subprocess.run([sys.executable, str(HERE / "gather_day.py"), "--root", str(self.root), "--tz", "UTC", "--since", since, "--until", until, *extra],
                           capture_output=True, text=True, cwd=self.top)
        return r.returncode, r.stdout, r.stderr

    def git(self, *args, at=None):
        env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Ann", GIT_COMMITTER_NAME="Ann",
                   GIT_AUTHOR_EMAIL="a@example.org", GIT_COMMITTER_EMAIL="a@example.org")
        if at:
            env.update(GIT_AUTHOR_DATE=at, GIT_COMMITTER_DATE=at)
        return subprocess.run(["git", "-C", str(self.work), *args], check=True, capture_output=True, text=True, env=env).stdout

    def commit(self, name, at, subject):
        (self.work / name).write_text(subject)
        self.git("add", name)
        self.git("commit", "-q", "-m", subject, at=at)

    def test_requests_with_what_came_back(self):
        self.session("one", row("user", f"{DAY}T09:00", "Count the visitors of the north door", self.work),
                     said(f"{DAY}T09:05", "I will read the counter first.", self.work, self.work / "notes.md"),
                     said(f"{DAY}T09:20", "214 visitors, half of them before ten.", self.work),
                     row("user", f"{DAY}T09:30", "And the south door?", self.work),
                     said(f"{DAY}T09:40", "The south counter was off.", self.work))
        code, out, err = self.run_it()
        self.assertEqual(code, 0, err)
        self.assertIn("09:00 asked: Count the visitors", out)
        self.assertIn("09:20 came back: 214 visitors", out)
        self.assertNotIn("I will read the counter first", out)
        self.assertIn("wrote: notes.md", out)
        self.assertIn("09:40 came back: The south counter was off.", out)

    def test_only_the_window_but_with_the_first_request(self):
        self.session("old", row("user", "2026-05-10T09:00", "Find out why the hall is empty at noon", self.work), said("2026-05-10T09:20", "Lunch.", self.work),
                     row("user", f"{DAY}T10:00", "Go on", self.work), said(f"{DAY}T10:10", "Done.", self.work),
                     row("user", "2026-05-13T08:00", "Next day question", self.work), said("2026-05-13T08:10", "Next day reply.", self.work))
        out = self.run_it()[1]
        self.assertIn("began 2026-05-10 with: Find out why the hall is empty", out)
        self.assertIn("1 request", out)
        self.assertNotIn("Next day", out)
        self.assertNotIn("Lunch", out)

    def test_no_reply_and_control_commands(self):
        self.session("open", row("user", f"{DAY}T18:00", "<command-name>/compact</command-name><command-args></command-args>", self.work),
                     row("user", f"{DAY}T18:05", "Draw the map again", self.work))
        out = self.run_it()[1]
        self.assertNotIn("/compact", out)
        self.assertIn("no reply in the window", out)
        self.assertIn("- no reply yet: 18:05 work: Draw the map again", out)

    def test_entry_and_project_filters(self):
        self.session("bot", row("user", f"{DAY}T07:00", "judge this", self.work, "sdk-cli"), said(f"{DAY}T07:01", "ok", self.work, entry="sdk-cli"))
        self.session("mine", row("user", f"{DAY}T08:00", "hello there", self.work))
        out = self.run_it("--skip-entry", "sdk-cli")[1]
        self.assertNotIn("judge this", out)
        self.assertIn("hello there", out)
        self.assertEqual(self.run_it("--project", "elsewhere")[0], 1)

    def test_codex_session(self):
        rows = [{"timestamp": f"{DAY}T11:00:00.000Z", "type": "session_meta", "payload": {"id": "c0de", "cwd": str(self.work), "source": "cli"}},
                {"timestamp": f"{DAY}T11:00:05.000Z", "type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "Sort the slides"}]}},
                {"timestamp": f"{DAY}T11:01:00.000Z", "type": "response_item", "payload": {"type": "custom_tool_call", "name": "apply_patch", "call_id": "1",
                                                                                          "input": "*** Begin Patch\n*** Add File: order.md\n+x\n*** End Patch"}},
                {"timestamp": f"{DAY}T11:02:00.000Z", "type": "response_item", "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Sorted by room."}]}}]
        self.session("codex", *map(json.dumps, rows))
        out = self.run_it()[1]
        self.assertIn("Sort the slides", out)
        self.assertIn("Sorted by room.", out)
        self.assertIn("wrote: order.md", out)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_commits(self):
        self.git("init", "-q", "-b", "main")
        self.commit("a.txt", "2026-05-11T23:50:00+00:00", "yesterday late")
        self.commit("b.txt", f"{DAY}T00:10:00+00:00", "just after midnight")
        self.git("checkout", "-q", "-b", "side")
        self.commit("c.txt", f"{DAY}T12:00:00+00:00", "on a side branch")
        self.git("update-ref", "refs/snapshots/1", self.git("commit-tree", "HEAD^{tree}", "-m", "tool snapshot", at=f"{DAY}T12:30:00+00:00").strip())
        self.git("checkout", "-q", "main")
        self.git("cherry-pick", "side", at=None)   # the same work a second time, as after a rebase
        code, out, _ = self.run_it("--repo", str(self.work), until="2100-01-01")
        self.assertEqual(code, 0)
        self.assertIn("00:10", out)
        self.assertIn("just after midnight", out)
        self.assertEqual(out.count("on a side branch"), 1, out)
        self.assertNotIn("yesterday late", out)
        self.assertNotIn("tool snapshot", out)
        self.assertIn("commits but no session here", out)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_repository_found_through_a_written_file(self):
        self.git("init", "-q", "-b", "main")
        self.commit("a.txt", f"{DAY}T08:00:00+00:00", "from another folder")
        other = self.top / "other"
        other.mkdir()
        self.session("s", row("user", f"{DAY}T09:00", "Write the list", other), said(f"{DAY}T09:10", "Written.", other, self.work / "list.md"))
        self.assertIn("from another folder", self.run_it()[1])

    def test_changed_files_in_a_folder(self):
        noon = datetime(2026, 5, 12, 12, tzinfo=timezone.utc).timestamp()
        for name, t in (("new.csv", noon), ("old.csv", noon - 5 * 86400), (".hidden", noon)):
            (self.work / name).write_text("x")
            os.utime(self.work / name, (t, t))
        code, out, _ = self.run_it("--folder", str(self.work))
        self.assertEqual(code, 0)
        self.assertIn("12:00 new.csv", out)
        self.assertNotIn("old.csv", out)
        self.assertNotIn(".hidden", out)

    def test_out_writes_one_file_and_masks_secrets(self):
        self.session("s", row("user", f"{DAY}T09:00", "use password: hunter2hunter2 for the counter", self.work), said(f"{DAY}T09:01", "ok", self.work))
        before = {p for p in self.top.rglob("*")}
        code, out, _ = self.run_it("--out", str(self.top / "day.md"))
        self.assertEqual(code, 0)
        self.assertEqual({p for p in self.top.rglob("*")} - before, {self.top / "day.md"})
        self.assertNotIn("asked", out)
        self.assertNotIn("hunter2", (self.top / "day.md").read_text())

    def test_the_sheet_is_private_and_replaces_nothing_else(self):
        self.session("s", row("user", f"{DAY}T09:00", "half \ud83d an emoji", self.work))
        (self.top / "thesis.md").write_text("ten years")
        self.assertEqual(self.run_it("--out", str(self.top / "thesis.md"))[0], 2)
        self.assertEqual((self.top / "thesis.md").read_text(), "ten years")
        for _ in range(2):      # its own sheet it does replace
            self.assertEqual(self.run_it("--out", str(self.top / "day.md"))[0], 0)
        self.assertEqual((self.top / "day.md").stat().st_mode & 0o777, 0o600)

    def test_answered_after_midnight(self):
        self.session("late", row("user", f"{DAY}T23:59", "Draw the map", self.work), said("2026-05-13T00:04", "Drawn.", self.work))
        out = self.run_it()[1]
        self.assertIn("came back after the window, at 05-13 00:04", out)
        self.assertNotIn("no reply yet", out)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_git_reads_everything_or_says_so_and_writes_nothing(self):
        self.git("init", "-q", "-b", "main")
        self.commit("ab_notes.md", f"{DAY}T08:00:00+00:00", "first")
        (self.work / "new").mkdir()
        (self.work / "new" / "table.csv").write_text("1")
        os.utime(self.work / "new", (1, 1))                       # the folder is old, the file in it is not
        self.git("mv", "ab_notes.md", "m\u1edbi  2.md")
        (self.work / "notes.md").write_text("in the list of ignored files")
        (self.work / ".git" / "info" / "exclude").write_text("notes.md\n")
        os.utime(self.work / "new" / "table.csv")
        index = (self.work / ".git" / "index").read_bytes()
        out = self.run_it("--repo", str(self.work), until="2100-01-01")[1]
        self.assertIn("new/table.csv", out)
        self.assertIn("m\u1edbi  2.md", out)
        self.assertNotIn(" notes.md", out)
        self.assertEqual((self.work / ".git" / "index").read_bytes(), index)
        (self.work / ".git" / "HEAD").write_text("rubbish")
        self.assertIn("git could not read this", self.run_it("--repo", str(self.work), until="2100-01-01")[1])

    def test_empty_and_wrong(self):
        self.assertEqual(self.run_it()[0], 1)
        self.assertEqual(self.run_it(since="soon")[0], 2)
        self.assertEqual(self.run_it(since="2026-05-13", until=DAY)[0], 2)
        self.assertEqual(self.run_it("--folder", str(self.top / "nowhere"))[0], 2)


if __name__ == "__main__":
    done = unittest.main(exit=False).result
    if not done.wasSuccessful():
        sys.exit(1)
    print("gather_day.py: all checks passed" + (f", {len(done.skipped)} skipped" if done.skipped else ""))
