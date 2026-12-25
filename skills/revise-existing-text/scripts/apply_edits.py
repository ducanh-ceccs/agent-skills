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

Write `<<<< x3` when the old text should occur three times and all three are to be replaced. A block file
is read strictly: a line outside a block, a block that is not closed, or a second line of ==== inside a
block (as under a heading in some Markdown) stops everything, because guessing where the old text ends
could put the wrong text in. Use JSON for text that holds such lines.

All edits are matched against the file as it was, so the order of the list does not matter and one edit
cannot see the result of another. Matching is exact, letter for letter. When an edit finds nothing, the
refusal says whether the text is there with other spacing, other capitals, other quote or dash signs, or
the same letters stored in another Unicode form, but it does not apply it that way. A file with Windows
line ends keeps them: line breaks in the edits are fitted to the file, and this is said in the output.

Before writing, a copy of the file is kept beside it as <name>.before-edits (use --no-backup to skip it).
A copy from an earlier run is not written over: the new one gets a number, and its name is printed with
the checksums before and after.

Status 0 when applied (or when a dry run would apply), 1 when refused, 2 when a file cannot be read or
written or the edits cannot be understood. Only the standard library is used. The file must be UTF-8.

What was checked is that each new text went where its old text stood, that often and nowhere else. What
was not checked is whether the new text is right, whether the sentence around it still reads well, and
whether the same fact stands elsewhere in other words and now disagrees.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from pathlib import Path

SIGNS = str.maketrans({**{c: "'" for c in "\u2018\u2019\u201a\u201b\u2032"}, **{c: '"' for c in "\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb"},
                       **{c: "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"}, "\u00a0": " ", "\u202f": " ", "\u2009": " "})


def read_edits(path: str) -> list[dict]:
    text = Path(path).read_text(encoding="utf-8-sig")
    if text.lstrip().startswith(("[", "{")):
        edits = json.loads(text)
        if not isinstance(edits, list):
            raise ValueError("the JSON must be a list of edits, [{\"old\": ..., \"new\": ...}, ...]")
        out = []
        for n, e in enumerate(edits, 1):
            if not isinstance(e, dict) or not isinstance(e.get("old"), str) or not isinstance(e.get("new"), str):
                raise ValueError(f"edit {n} needs \"old\" and \"new\", both as text")
            count = e.get("count", 1)
            if isinstance(count, bool) or not isinstance(count, int):
                raise ValueError(f"edit {n}: \"count\" must be a whole number")
            out.append({"old": e["old"], "new": e["new"], "count": count})
        return out
    edits, state, old, new, count, opened = [], "out", [], [], 1, 0
    for n, line in enumerate(text.split("\n"), 1):
        bare = line.rstrip(" \t\r")
        start = re.fullmatch(r"<<<<[ \t]*(?:x(\d+))?", bare)
        if state == "out":
            if start:
                state, old, new, count, opened = "old", [], [], int(start.group(1) or 1), n
            elif bare:
                raise ValueError(f"line {n} of the edits file is outside a block: {bare[:60]!r}. Nothing was applied.")
        elif start or (bare == "====" and state == "new"):
            raise ValueError(f"line {n} of the edits file: a second {bare[:4]} inside the block that starts on line {opened}. "
                             "If the text itself holds such a line, write this edit in JSON. Nothing was applied.")
        elif bare == "====":
            state = "new"
        elif bare == ">>>>":
            if state == "old":
                raise ValueError(f"the block that starts on line {opened} of the edits file has no ==== line. Nothing was applied.")
            edits.append({"old": "\n".join(old), "new": "\n".join(new), "count": count})
            state = "out"
        else:
            (old if state == "old" else new).append(line.rstrip("\r"))
    if state != "out":
        raise ValueError(f"the block that starts on line {opened} of the edits file is not closed with >>>>. Nothing was applied.")
    if not edits:
        raise ValueError("no edits found: expected JSON or blocks of <<<< old ==== new >>>>")
    return edits


def short(s: str, n: int = 70) -> str:
    s = s.replace("\r", "").replace("\n", "\u23ce")
    return s if len(s) <= n else s[: n - 3] + "..."


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def near_miss(old: str, text: str) -> str:
    """Why a text that was not found may still be there, tried from the most to the least likely reason."""
    squeeze = lambda s: re.sub(r"\s+", " ", s.strip())
    steps = [("with other spacing or line breaks", squeeze),
             ("in another Unicode form (the same letters, stored as letter plus accent or as one sign)", lambda s: unicodedata.normalize("NFC", s)),
             ("with other quote, dash or space signs", lambda s: s.translate(SIGNS)),
             ("with other capital letters", str.lower)]
    a, b = old, text
    for reason, f in steps:
        a, b = squeeze(f(a)), squeeze(f(b))
        if a and a in b:
            return f"; it is there {reason}, so copy the text from the file itself"
    return ""


def backup_path(path: str, raw: bytes) -> Path:
    """A name beside the file that holds no other earlier version yet."""
    n = 1
    while True:
        cand = Path(path + ".before-edits" + ("" if n == 1 else f".{n}"))
        if not cand.exists() or cand.read_bytes() == raw:
            return cand
        n += 1


def put(data: bytes, path: Path, like: Path) -> None:
    """Write a file whole or not at all: beside its place first, and then moved there in one step."""
    handle, name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(handle, "wb") as f:
            f.write(data)
        shutil.copymode(like, name)
        os.replace(name, path)
    except BaseException:
        os.unlink(name)
        raise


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
    except UnicodeDecodeError as e:
        print(f"cannot read: a file is not UTF-8 text ({e}). Convert it first, nothing was changed.", file=sys.stderr)
        return 2
    except (OSError, ValueError) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2

    # A file with Windows line ends keeps them: line breaks of the edits are fitted to the file.
    crlf = "\r\n" in text and not re.search(r"(?<!\r)\n", text)
    if crlf:
        for e in edits:
            e["old"], e["new"] = (re.sub(r"\r?\n", "\r\n", e[k]) for k in ("old", "new"))
        print("the file has Windows line ends (CR LF): line breaks in the edits were fitted to it")
    elif "\r\n" in text:
        print("note: the file mixes Windows and Unix line ends, so an edit over several lines may not be found")

    spans, bad = [], 0
    for n, e in enumerate(edits, 1):
        old, new, want = e["old"], e["new"], e["count"]
        found = [m.start() for m in re.finditer(re.escape(old), text)] if old else []
        lines = ", ".join(str(text.count("\n", 0, p) + 1) for p in found[:6]) + (" ..." if len(found) > 6 else "")
        if not old:
            verdict = "REFUSED: the text to find is empty"
        elif want < 1:
            verdict = f"REFUSED: the expected count is {want}, it must be 1 or more"
        elif old == new:
            verdict = "REFUSED: old and new are the same"
        elif len(found) != want:
            verdict = f"REFUSED: found {len(found)} times, expected {want}" + (f" (lines {lines})" if found else "")
            if not found:
                verdict += near_miss(old, text)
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
        print(f"\ndry run: all {len(edits)} edits fit, {len(spans)} place{'s' if len(spans) != 1 else ''} would change")
        return 0
    kept, place = "", Path(a.file).resolve()         # behind a link, the file itself
    try:
        if not a.no_backup:
            copy = backup_path(a.file, raw)
            if not copy.exists():
                put(raw, copy, place)
                shutil.copystat(place, copy)            # the copy keeps the date of the version it holds
            kept = f"; the earlier version is in {copy}"
        put(result.encode("utf-8"), place, place)
    except OSError as e:
        print(f"cannot write: {e}. The file was not changed.", file=sys.stderr)
        return 2
    print(f"\nwritten: {len(spans)} place{'s' if len(spans) != 1 else ''} changed; sha256 {digest(raw)} -> {digest(result.encode('utf-8'))}{kept}")
    print("Each new text stands where its old text stood. Whether the new text is right was not checked.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
