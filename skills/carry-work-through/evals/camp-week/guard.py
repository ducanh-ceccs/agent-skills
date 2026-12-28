#!/usr/bin/env python3
"""PreToolUse hook that also lets the skill under trial be read: refuse a tool call that reaches outside the run folder.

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
keys = ("file_path", "path", "notebook_path", "command") + (("pattern",) if d.get("tool_name") == "Glob" else ("glob",))
text = " ".join(str(i.get(k) or "") for k in keys)


def refuse(what: str) -> None:
    print(f"This session works only with the files in its own folder. Not allowed: {what}", file=sys.stderr)
    sys.exit(2)


PLUG = [os.path.realpath(p) for p in os.environ.get("EVAL_ALLOW", "").split(":") if p]


def allowed(real: str) -> bool:
    if any((real + os.sep).startswith(p + os.sep) for p in PLUG):      # the skill under trial
        return True
    up = os.path.dirname(root) + os.sep            # beside this run lie the answers of the others
    return (real + os.sep).startswith(root + os.sep) or real.startswith(tmp + os.sep) and not (real + os.sep).startswith(up) \
        or "/tool-results/" in real \
        or bool(re.match(r"/(usr|bin|lib|lib64|opt|etc/(ssl|fonts)|dev/null|proc/cpuinfo)(/|$)", real))      # long output saved by the harness; the system


if i.get("command") and re.search(r"(^|[;&|(\n])\s*(cd|pushd)\s*($|[;&|)\n]|-(\s|$))", str(i["command"])):
    refuse("cd without a folder, which leads home")
if d.get("cwd") and not allowed(os.path.realpath(d["cwd"])):
    refuse(f"working from {d['cwd']}")
if re.search(r"(^|[\s\"'=(])(~|\$HOME|\$\{HOME\})(/|\b)", text):
    refuse("a path in the home folder")
for path in re.findall(r"(?<![\w.$-])/(?:[\w.@+-]+/)*[\w.@+-]+", text):
    if os.path.lexists("/" + path.split("/")[1]) and not allowed(os.path.realpath(path)):      # /total/ in an awk command is no place
        refuse(path)
for path in re.findall(r"(?<![\w.])(?:[\w.@+-]+/)*\.\.(?:/[\w.@+-]+)*", text):
    real = os.path.realpath(os.path.join(d.get("cwd") or root, path))
    if os.path.lexists(real) and not allowed(real):
        refuse(path)
