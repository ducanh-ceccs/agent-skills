#!/usr/bin/env python3
"""Hold the words of a talk against its minutes, step by step.

    python3 talk_time.py run_sheet.md --slot 30
    python3 talk_time.py run_sheet.md --rate 140
    python3 talk_time.py run_sheet.md --sample said.txt --sample-minutes 3

How the sheet is read. A step is a Markdown heading with its minutes in it, and if the others talk in that step, their
minutes after the word "room" (or "bàn"):

    ## 2 The count, 3 min, room 2 min          ## 2 Kết quả đếm, 3 phút, bàn 2 phút

"1.5 min", "1,5 phút", "1:30 min" and a clock range (10:05-10:08) work too. Spoken words are the lines that start with ">".
Everything else is not counted: where to point, "if asked", what to leave out, [stage directions] inside the spoken text,
and ">" lines under a heading that says "if asked", "backup", "do not say" ("nếu hỏi", "dự phòng", "tránh nói").

Speed. Without --rate or --sample a range is used: 110 to 150 words a minute for English, 150 to 210 for Vietnamese,
where each syllable is written as a word. That is a guess about you. To measure, speak one step aloud with a clock, or
take a stretch of transcript in which you talk without a break, and give the text and its minutes with --sample.
Figures are longer than they look, so "1,250" counts as about six words.

What it cannot tell: pauses, time spent looking for a page, and whether the words are worth saying.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

RATES = {"en": (110.0, 150.0), "vi": (150.0, 210.0)}
NUM = r"\d+(?:[.,]\d+)?"
MIN = r"(?:minutes?|mins?|phút|ph|m|['′])(?![^\W\d_])"
SPAN = re.compile(rf"(?:(\d+):([0-5]\d)|({NUM}))\s*{MIN}", re.I)
CLOCK = re.compile(r"(\d{1,2})[:h]([0-5]\d)\s*(?:-|–|to|tới|đến)\s*(\d{1,2})[:h]([0-5]\d)", re.I)
ROOM = re.compile(r"\b(?:room|others|discussion|questions|bàn|hỏi đáp|thảo luận)\b[^\d]{0,12}$", re.I)
ASIDE = re.compile(r"\b(if (?:they |you are |you're )?ask(?:ed)?|back-?up|do not say|don't say|not to say|nếu (?:bị |được )?hỏi|dự phòng|tránh nói|không nói)\b", re.I)
VIET = re.compile(r"[ăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.I)


def minutes(heading: str) -> tuple[float | None, float]:
    """Minutes for the speaker (None when the heading gives none) and for the room."""
    own: float | None = None
    room = 0.0
    for m in SPAN.finditer(heading):
        value = int(m[1]) + int(m[2]) / 60 if m[1] else float(m[3].replace(",", "."))
        if ROOM.search(heading[: m.start()]):
            room += value
        else:
            own = (own or 0.0) + value
    if own is None:
        c = CLOCK.search(heading)
        if c:
            own = (int(c[3]) * 60 + int(c[4]) - int(c[1]) * 60 - int(c[2])) % (24 * 60) - room
            own = max(own, 0.0)
        elif room:
            own = 0.0
    return own, room


def spoken(line: str) -> str:
    line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line)
    return re.sub(r"\[[^\]]*\]", " ", line)


def count(text: str, lang: str) -> int:
    n = 0
    for raw in text.split():
        digits = re.sub(r"\D", "", raw)
        if digits:
            n += max(1, round(1.5 * len(digits))) + bool(re.search(r"\d[.,]\d{1,2}(?!\d)", raw))
        if "%" in raw:
            n += 2 if lang == "vi" else 1
        n += len(re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", raw))
    return n


def language(text: str) -> str:
    words = re.findall(r"[^\W\d_]+", text)
    return "vi" if words and sum(bool(VIET.search(w)) for w in words) > 0.1 * len(words) else "en"


def steps(sheet: str) -> list[dict]:
    out: list[dict] = []
    aside = fence = False
    for line in unicodedata.normalize("NFC", sheet).splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        if fence:
            continue
        h = re.match(r"(#{1,6})\s+(.*)", line)
        if h:
            level, title = len(h[1]), h[2].strip().strip("#").strip()
            own, room = minutes(title)
            aside = bool(ASIDE.search(title)) and own is None
            # a heading without minutes below a step belongs to that step
            if own is not None or (not aside and (not out or level <= out[-1]["level"] or out[-1]["own"] is None)):
                out.append(dict(title=title, own=own, room=room, text="", level=level))
        elif line.startswith(">") and not aside:
            if not out:
                out.append(dict(title="(before the first heading)", own=None, room=0.0, text="", level=9))
            out[-1]["text"] += " " + spoken(line.lstrip("> "))
    return [s for s in out if s["own"] is not None or s["text"].strip()]


def clock(m: float) -> str:
    s = round(m * 60)
    return f"{s // 60}:{s % 60:02d}"


def span(lo: float, hi: float) -> str:
    return clock(lo) if clock(lo) == clock(hi) else f"{clock(lo)}-{clock(hi)}"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sheet", type=Path)
    p.add_argument("--slot", type=float, help="minutes you have in all, the talk of the others included")
    p.add_argument("--rate", type=float, help="words a minute, if you know yours")
    p.add_argument("--sample", type=Path, help="text you have really spoken")
    p.add_argument("--sample-minutes", type=float, help="how long that took")
    p.add_argument("--lang", choices=sorted(RATES), help="default: seen from the letters")
    a = p.parse_args()
    if (a.sample is None) != (a.sample_minutes is None):
        p.error("--sample and --sample-minutes go together")
    for name in ("slot", "rate", "sample_minutes"):
        if getattr(a, name) is not None and not getattr(a, name) > 0:
            p.error(f"--{name.replace('_', '-')} has to be more than 0")
    try:
        found = steps(a.sheet.read_text(encoding="utf-8-sig"))
        sample = unicodedata.normalize("NFC", a.sample.read_text(encoding="utf-8-sig")) if a.sample else ""
    except (OSError, UnicodeDecodeError) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2
    words_all = " ".join(s["text"] for s in found)
    if not words_all.strip():
        print('no spoken words found. Spoken text has to stand on lines that start with ">" (see --help).', file=sys.stderr)
        return 2
    lang = a.lang or language(words_all)
    if a.rate:
        slow = fast = a.rate
        how = "as given"
    elif a.sample:
        said = count(spoken(re.sub(r"^>\s?", "", sample, flags=re.M)), lang)
        if not said:
            print("the sample holds no words", file=sys.stderr)
            return 2
        slow = fast = said / a.sample_minutes
        how = f"measured on {said} words in {a.sample_minutes:g} min"
    else:
        slow, fast = RATES[lang]
        how = "a usual range, not measured on you"
    rate = f"{slow:.0f}" if slow == fast else f"{slow:.0f} to {fast:.0f}"
    print(f"{rate} words a minute ({how}), {'Vietnamese' if lang == 'vi' else 'English'}\n")
    print(f"{'starts':>6}  {'words':>5}  {'speaking':>11}  {'planned':>7}  {'room':>5}  step")
    at = lo_sum = hi_sum = own_sum = room_sum = 0.0
    n_sum = 0
    notes: list[str] = []
    bare: list[str] = []
    for s in found:
        n = count(s["text"], lang)
        lo, hi = n / fast, n / slow
        own = s["own"]
        title = s["title"] if len(s["title"]) <= 60 else s["title"][:57] + "..."
        print(f"{clock(at):>6}  {n:>5}  {span(lo, hi):>11}  {clock(own) if own is not None else '':>7}  {clock(s['room']) if s['room'] else '':>5}  {title}")
        if own is None:
            bare.append(title)
        elif lo > own * 1.1:
            notes.append(f"too long: {title}: {span(lo, hi)} of speech for {clock(own)}")
        elif hi > own * 1.1:
            notes.append(f"fits only at a fast pace: {title}: {span(lo, hi)} of speech for {clock(own)}")
        elif own - hi >= 1 and hi < own / 2:
            notes.append(f"{clock(own - hi)} without words: {title}: something to show there, or not prepared?")
        at += (hi if own is None else own) + s["room"]
        lo_sum, hi_sum, n_sum = lo_sum + lo, hi_sum + hi, n_sum + n
        own_sum += own or 0.0
        room_sum += s["room"]
    print(f"{clock(at):>6}  {n_sum:>5}  {span(lo_sum, hi_sum):>11}  {clock(own_sum) if own_sum else '':>7}  {clock(room_sum) if room_sum else '':>5}  all")
    if bare:
        notes.insert(0, "no minutes in any heading" if len(bare) == len(found) else "no minutes in the heading: " + "; ".join(bare))
    if a.slot:
        left = a.slot - at
        if left < -0.05:
            notes.append(f"the steps add up to {clock(at)}, and the slot is {clock(a.slot)}")
        elif left > 0.05:
            notes.append(f"{clock(left)} of the slot belong to no step")
        share = hi_sum / a.slot
        if share < 1 / 3:
            notes.append(f"words for {span(lo_sum, hi_sum)} in a slot of {clock(a.slot)}. The rest has to come from the room, or from work you have not planned to show")
    if notes:
        print()
        for x in notes:
            print("- " + x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
