#!/usr/bin/env python3
"""PreToolUse hook for run_eval.py: refuse a tool call that reaches outside the run folder.

A courtesy to keep a trial from reading your other files, not a sandbox. It looks at the path a file tool acts on, or at the paths in a shell
command, and lets through those inside the project folder and the system's temporary folder.
"""
import json
import os
import re
import sys
import tempfile

d = json.load(sys.stdin)
root = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or d.get("cwd") or os.getcwd())
tmp = os.path.realpath(tempfile.gettempdir())
i = d.get("tool_input") or {}
# File tools: only the path they act on. Shell: the command. The text being written is not a path.
text = " ".join(str(i.get(k) or "") for k in ("file_path", "path", "notebook_path", "command"))


def refuse(what: str) -> None:
    print(f"This session works only with the files in its own folder. Not allowed: {what}", file=sys.stderr)
    sys.exit(2)


if re.search(r"(^|[\s\"'=(])(~|\$HOME|\$\{HOME\})(/|\b)", text) or re.search(r"(^|[\s\"'/])\.\./\.\.", text):
    refuse("a path in the home folder or above this folder")
for path in re.findall(r"(?<![\w.$-])/(?:[\w.@+-]+/)*[\w.@+-]+", text):
    real = os.path.realpath(path)
    inside = real == root or real.startswith(root + os.sep)
    scratch = real.startswith(tmp + os.sep) and not real.startswith(os.path.dirname(root) + os.sep)
    if "/tool-results/" in real:
        continue  # long tool output that the harness saved for the session
    system = re.match(r"/(usr|bin|lib|lib64|opt|etc/(ssl|fonts)|dev/null|proc/cpuinfo)(/|$)", real)
    if not (inside or scratch or system):
        refuse(path)
