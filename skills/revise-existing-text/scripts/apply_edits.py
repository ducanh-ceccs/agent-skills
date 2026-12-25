#!/usr/bin/env python3
"""Apply a list of exact replacements to a text file, and refuse the whole list if any of them does not fit.

    apply_edits.py report.md edits.json            # apply
    apply_edits.py report.md edits.txt --dry-run   # only show what would happen
    apply_edits.py report.md --old "35 %" --new "38 %"

Each edit names the text to find, the text to put there, and how often the old text is expected in the file
(once, unless said otherwise). The file is changed only when every edit finds its text exactly that often
and no two edits touch the same place. Otherwise nothing is written and the edits that did not fit are
listed with what was found. This catches the two quiet failures of search and replace: a replacement that
matched nothing, and one that also hit a place nobody looked at.

The edits file is either JSON, a list of {"old": "...", "new": "...", "count": 1}, or plain text in blocks:

    <<<<
    the text as it stands, over as many lines as needed
    ====
    the text that replaces it
    >>>>

Write `<<<< x3` when the old text should occur three times and all three are to be replaced.

All edits are matched against the file as it was, so the order of the list does not matter and one edit
cannot see the result of another. Before writing, a copy of the file is kept beside it as
<name>.before-edits (use --no-backup to skip it), and the checksums before and after are printed.

Status 0 when applied (or when a dry run would apply), 1 when refused, 2 when a file cannot be read.
Only the standard library is used. It does not know whether the new text is right, only that it went
where it was meant to go and nowhere else.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path


def read_edits(path: str) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8")
    if text.lstrip().startswith("["):
        edits = json.loads(text)
        if not all(isinstance(e, dict) and "old" in e and "new" in e for e in edits):
            raise ValueError("every edit needs \"old\" and \"new\"")
        return [{"old": e["old"], "new": e["new"], "count": int(e.get("count", 1))} for e in edits]
    edits = []
    for m in re.finditer(r"^<<<<[ \t]*(?:x(\d+))?[ \t]*\n(.*?)\n====[ \t]*\n(.*?)\n?>>>>[ \t]*$", text, re.S | re.M):
        edits.append({"old": m.group(2), "new": m.group(3), "count": int(m.group(1) or 1)})
    if not edits:
        raise ValueError("no edits found: expected JSON or blocks of <<<< old ==== new >>>>")
    return edits


def short(s: str, n: int = 70) -> str:
    s = s.replace("\n", "\u23ce")
    return s if len(s) <= n else s[: n - 3] + "..."


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("edits", nargs="?", help="JSON or block file with the edits")
    ap.add_argument("--old")
    ap.add_argument("--new")
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-backup", action="store_true")
    a = ap.parse_args()
    try:
        raw = Path(a.file).read_bytes()
        text = raw.decode("utf-8")
        if a.old is not None and a.new is not None and not a.edits:
            edits = [{"old": a.old, "new": a.new, "count": a.count}]
        elif a.edits and a.old is None and a.new is None:
            edits = read_edits(a.edits)
        else:
            ap.error("give an edits file, or --old and --new")
    except (OSError, ValueError) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2

    spans, bad = [], 0
    for n, e in enumerate(edits, 1):
        old, new, want = e["old"], e["new"], e["count"]
        found = [m.start() for m in re.finditer(re.escape(old), text)] if old else []
        lines = ", ".join(str(text.count("\n", 0, p) + 1) for p in found[:6]) + (" ..." if len(found) > 6 else "")
        if not old:
            verdict = "REFUSED: the text to find is empty"
        elif old == new:
            verdict = "REFUSED: old and new are the same"
        elif len(found) != want:
            verdict = f"REFUSED: found {len(found)} times, expected {want}" + (f" (lines {lines})" if found else "")
            if not found and old.strip() and re.sub(r"\s+", " ", old.strip()) in re.sub(r"\s+", " ", text):
                verdict += "; it is there with other spacing or line breaks"
        else:
            verdict = f"fits, line {lines}"
            spans += [(p, p + len(old), new, n) for p in found]
        bad += verdict.startswith("REFUSED")
        print(f"{n:>3}. {verdict}\n       old: {short(old)}\n       new: {short(new)}")
    spans.sort()
    for (s1, e1, _, n1), (s2, e2, _, n2) in zip(spans, spans[1:]):
        if s2 < e1:
            print(f"REFUSED: edits {n1} and {n2} touch the same place (line {text.count(chr(10), 0, s2) + 1})")
            bad += 1
    if bad:
        print(f"\nnothing written: {bad} of {len(edits)} edits do not fit")
        return 1
    out, last = [], 0
    for s, e, new, _ in spans:
        out += [text[last:s], new]
        last = e
    result = "".join(out) + text[last:]
    if a.dry_run:
        print(f"\ndry run: all {len(edits)} edits fit, {len(spans)} places would change")
        return 0
    if not a.no_backup:
        shutil.copy2(a.file, a.file + ".before-edits")
    Path(a.file).write_bytes(result.encode("utf-8"))
    print(f"\nwritten: {len(spans)} places changed; sha256 {digest(raw)} -> {digest(result.encode('utf-8'))}"
          + ("" if a.no_backup else f"; the earlier version is in {a.file}.before-edits"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
