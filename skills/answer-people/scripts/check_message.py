#!/usr/bin/env python3
"""Look through a message, ticket or note before it goes to somebody else.

    check_message.py message.md                                  what the reader cannot open, and what binds the sender
    check_message.py message.md --theirs mail.txt                also names and codes the reader has not used
    check_message.py message.md --sent last_week.txt [more ...]  also what was told differently before

It lists, with line numbers:
- places only the sender can open: paths on a disk, file:// and localhost addresses, links to a file beside
  the message, and links to a host given with --private (repeatable);
- files named in the running text without a link the reader can follow. Three answers are possible: they have
  it (say where, from the root they know), they do not need it (leave it out), or only you have it (send it);
- sentences that bind the sender: we will, by Friday, already done, checked, never again (English and
  Vietnamese; add your own expressions with --binding). Each has to be true, and yours to promise;
- with --theirs: codes such as AB-12, v3.1 or run_07 that do not occur in what the reader wrote. A code the
  reader uses daily is no fault, so give their messages, all you have of them. And when they asked for a line or
  a few sentences (English and Vietnamese), how many the message has;
- with --sent: sentences of earlier messages that speak of the same thing with other numbers, side by side.

Nothing here is an error by itself. The list says where to look. It cannot tell whether the message answers
the question, whether a promise is wise, whether a link works for the reader when its address looks public,
or whether the earlier number or the present one is right.

Status 0 when nothing was found, 1 when there is something to look at, 2 when a file cannot be read.
Standard library only. Text files in UTF-8 (Markdown, plain text).
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

PATHS = [re.compile(p) for p in (
    r"file://\S+", r"(?:https?://)?(?:localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+)(?::\d+)?\S*",
    r"(?<![\w/.:])(?:~|\$HOME)/[\w.][^\s)>\]`\"']*", r"(?<![\w:/.])/(?:home|Users|mnt|media|tmp|var|data|opt|srv|root|Volumes)/[^\s)>\]`\"']+",
    r"\b[A-Za-z]:\\[^\s)>\]`\"']+", r"\\\\[\w.-]+\\[^\s)>\]`\"']+")]
FILE = re.compile(r"(?<![\w/.:~-])(?:[\w.-]+/)+[\w.-]+\.[A-Za-z]\w{0,4}\b|(?<=`)[\w.-]+\.[A-Za-z]\w{0,4}(?=[`:#])")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?[^)]*\)|(?:src|href)=[\"']([^\"']+)")
BINDING = [r"\b(?:we|i)(?:'ll| will| shall| promise| guarantee| commit)\b", r"\bwill be (?:ready|done|sent|finished|fixed|there)\b",
           r"\b(?:by|before|no later than|until) (?:mon|tues|wednes|thurs|fri|satur|sun)day\b", r"\b(?:by|before) (?:tomorrow|tonight|noon|the end of|next week)",
           r"\b(?:we|i)(?:'ve| have) (?:\w+ )?(?:checked|verified|tested|confirmed|made sure|fixed)\b", r"\b(?:never|not) (?:happen )?again\b", r"\bfrom now on\b",
           r"\b(?:em|mình|tôi|anh|chị|bọn em|bên em|nhóm|chúng tôi|chúng em) sẽ\b", r"\bsẽ (?:gửi|chạy|sửa|bổ sung|cập nhật|xong|không lặp lại)\b", r"\b(?:đã|vừa) (?:kiểm|sửa|xong|gửi|chạy lại|xác nhận)",
           r"\btrước (?:thứ|ngày mai|cuối tuần|chủ nhật)", r"\b(?:cam kết|bảo đảm|đảm bảo|từ nay)\b", r"\bkhông để\b.{0,30}\blặp lại\b"]
CODE = re.compile(r"\b(?:[A-Z]{1,5}-?\d{1,4}(?:[.-]\d+)*[A-Z]?|v\d+(?:\.\d+)+|[A-Za-z]+(?:_\w+)*_\d+\w*|(?=[a-f]*\d)[0-9a-f]{7,40})\b")
ONE, FEW = r"(?:one|1|a single|một)", r"(?:a few|a couple of|two or three|two|three|2|3|vài ba|vài|mấy|hai ba|hai|ba)"
SHORT = [(3, re.compile(rf"\b(?:in|just|only|send me|give me|with) {ONE} (?:short )?(?:line|sentence)\b|\b{ONE} (?:câu|dòng) (?:thôi|là đủ)\b", re.I)),
         (6, re.compile(rf"\b{FEW} (?:short )?(?:lines|sentences|words)\b|\b(?:briefly|keep it short|short answer|in short)\b"
                        rf"|\b{FEW} (?:câu|dòng|chữ)\b(?! hỏi)|\b(?:trả lời|viết|nhắn|nói) (?:thật )?ngắn\b|\bngắn (?:gọn|thôi)\b", re.I))]
NUMBER = re.compile(r"(?<![\w.,-])\d+(?:[.,]\d+)*(?![\w-])")
COMMON = set("""the a an and or of to in on at for with from by is are was were be been this that these those it its as we you i our your they he she not no but if
có là và của cho các những được với một này đó thì mà ở trong ngày khi đã sẽ không theo từ về như để""".split())


def norm(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def content(line: str) -> set[str]:
    return {w for w in re.findall(r"[^\W\d_]+", norm(line).lower()) if w not in COMMON and len(w) > 1}


END = r"(?<=[.!?;])\s+|\n(?=[ \t]*(?:\n|[-*+|#>]|\d+[.)]\s))"


def sentences(text: str) -> list[tuple[int, str]]:
    """Line and words of each sentence, list item or table row. A sentence may run over a line break, as in most mails."""
    out, line = [], 1
    for part in re.split(f"({END})", text):
        words = " ".join(part.split())
        if words:
            out.append((line + part[:len(part) - len(part.lstrip())].count("\n"), words))
        line += part.count("\n")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("message")
    ap.add_argument("--theirs", nargs="+", default=[], metavar="FILE", help="what the reader wrote")
    ap.add_argument("--sent", nargs="+", default=[], metavar="FILE", help="what they were sent before")
    ap.add_argument("--private", action="append", default=[], metavar="HOST", help="a host the reader has no access to")
    ap.add_argument("--binding", action="append", default=[], metavar="REGEX", help="a further expression that binds you")
    a = ap.parse_args()
    try:
        text = norm(Path(a.message).read_text(encoding="utf-8-sig"))
        theirs = norm("\n".join(Path(p).read_text(encoding="utf-8") for p in a.theirs)).lower()
        sent = [(p, norm(Path(p).read_text(encoding="utf-8"))) for p in a.sent]
        binding = re.compile("|".join(BINDING + a.binding), re.I)
    except UnicodeDecodeError as e:
        print(f"cannot read: a file is not UTF-8 text ({e}). Save a Word file or a mail as plain text first.", file=sys.stderr)
        return 2
    except (OSError, re.error) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2
    earlier = [(Path(p).name, k, o, set(NUMBER.findall(o)), content(o)) for p, old in sent for k, o in sentences(old)]
    earlier = [e for e in earlier if e[3]]
    found: dict[str, dict[str, None]] = {}          # the lines of each heading once, in order

    def add(title: str, n: int, what: str) -> None:
        found.setdefault(title, {})[f"  line {n}: {what[:200]}"] = None

    for n, line in enumerate(text.splitlines(), 1):
        links = [g for m in LINK.finditer(line) for g in m.groups() if g]
        hits = [m.group(0).rstrip(".,;") for p in PATHS for m in p.finditer(line)]
        hits += [u for u in links if not re.match(r"[a-z][a-z0-9+.-]*:|#|//", u, re.I) and not any(h in u or u in h for h in hits)]
        hits += [u for u in re.findall(r"https?://[^\s)>\]\"']+", line) if any(h.lower() in u.lower() for h in a.private)]
        for h in hits:
            add("The reader cannot open this", n, h)
        rest = re.sub(r"\[[^\]]*\]\([^)]*\)|https?://\S+", " ", line)
        for f in dict.fromkeys(m.group(0) for m in FILE.finditer(rest)):
            if not any(f in h or h in f for h in hits):
                add("Named without a link. Do they have it, and do they need it?", n, f)
        if a.theirs:
            bare = re.sub(r"https?://\S+", " ", line)
            for c in dict.fromkeys(CODE.findall(bare)):
                if c.lower() not in theirs and not any(c in h for h in hits) and not (re.fullmatch(r"\d+", c)):
                    add("The reader has not used this name or code", n, c)
    parts = [s for _, s in sentences(text) if len(s.split()) > 3 and not re.fullmatch(r"[|:\s-]+", s)]
    asked = next(((most, m.group(0)) for most, words in SHORT for m in [words.search(theirs)] if m), None)
    if asked and len(parts) > asked[0]:
        found[f"They asked for a short answer ({asked[1]!r}). What can go into your note to the sender?"] = {
            f"  {len(parts)} sentences, list items or table rows, {len(text.split())} words": None}
    for n, s in sentences(text):
        m = binding.search(s)
        if m:
            add("This binds the sender. True, and yours to say?", n, f"[{m.group(0)}] {s}")
        nums = set(NUMBER.findall(s))
        if nums:
            c = content(s)
            for name, k, o, before, theirs_too in earlier:
                both = c & theirs_too
                if not nums <= before and len(both) >= 3 and len(both) >= 0.4 * min(len(c), len(theirs_too)):
                    add("Told differently before?", n, f"{s[:110]}\n      {name} line {k}: {o[:110]}")
    if not found:
        print("Nothing found. This does not say that the message answers the question.")
        return 0
    for title, lines in found.items():
        print(f"{title}")
        print("\n".join(lines))
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
