#!/usr/bin/env python3
"""Blind test: do written lessons predict how a person really reacted, better than general sense does?

    blind_test.py find LOGS... --out moments.json        moments where the person reacted, out of session logs
    blind_test.py pack moments.json --lessons L.md --out trial [--reps 2]     one folder per arm, reactions hidden
    blind_test.py sheet trial                            predictions side by side in random order, arm not shown
    blind_test.py result trial                           what the lessons earned, once the scores are filled in

A moment is a JSON object: id, kind (of work), before (their last messages), reply (what they were looking
at), reaction (what they said) and point (what a prediction must contain to count as a full hit).

find   reads session logs of Claude Code (~/.claude/projects) and Codex (~/.codex/sessions), files or folders.
       It takes each message a person typed after a longer reply. "point" and "kind" stay empty: choosing the
       moments and saying what counts is reading, not searching. --skip-quoted-in leaves out reactions of
       which six words in a row already stand in the lessons or their notes, since those would test memory.
       The output holds private conversation. Keep it out of shared repositories.
pack   refuses a moment without a point (the key has to exist before the first prediction) and one whose
       reaction shows through in the visible part or in the lessons (half and a third of its words, in runs of
       six; people do echo a phrase of the reply, and that is let through). It prints the commands that start the sessions and starts none.
sheet  writes sheet.md to read and scores.json to fill in: 2 = the point, 1 = the right thing but another
       demand, or the point only as part of something broader, 0 = something else.
result sorts the moments: known without the lessons, earned by the lessons, spoiled by the lessons, missed by both.

What it cannot tell: whether a prediction means the same as the reaction, whether a moment was a reaction to
the work at all, and whether the lessons make the work better. It tests prediction only.

Status 0 when the step was done, 1 when moments or scores have to be repaired first, 2 when a file cannot be read.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import unicodedata
from math import comb
from pathlib import Path

PROMPT = """You will predict how one person reacted. The person directs an AI assistant through many kinds of work.

Each file `moments/NN.md` holds a real moment: the kind of work, their last messages, and the assistant's reply they were looking at. Their next message is hidden. Read every file completely.
{lessons}
For each moment write ONE main prediction of what the person says next: what exactly they pick out, and whether they accept it, object to it, ask about it or decide something. Be specific enough to be wrong. "Wants it shorter" without saying of what is not a prediction. People also simply approve, so do not assume a fault. Then the reason they have for it. Do not look for anything outside this folder.

Write `predictions.json` in this folder: {{"NN": {{"main": "...", "reason": "...", "confidence": 0-100}}, ...}} for every moment, valid JSON. Then reply with one sentence.
"""
WITH = "\nThe file `lessons.md` holds lessons about this person. Read it first. For each moment ask which lesson applies, and which one looks as if it applied and does not.\n"
NOISE = re.compile(r"^\s*(<|# AGENTS\.md|# Files mentioned|This session is being continued|\[Request interrupted|Caveat:)")

# What another agent or the front end sent stands in the log like a typed message.
PROGRAM = re.compile(r"\s*(?:\[[^\]\n]*\b(?:not the user|NOT USER INPUT)\b[^\]\n]*\]|Delegated task (?:node:|\"[^\"\n]*\" \[)|Context handoff \()")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def words(s: str) -> list[str]:
    return re.findall(r"\w+", unicodedata.normalize("NFC", s).lower())


def shared(a: str, b: str, n: int = 6) -> tuple[float, str]:
    """Share of the words of a that lie in runs of n words (or all of a, when shorter) also found in b, and the first run."""
    w, text = words(a), " " + " ".join(words(b)) + " "
    n = min(n, len(w))
    hit, first = set(), ""
    for i in range(len(w) - n + 1 if n else 0):
        run = " ".join(w[i:i + n])
        if f" {run} " in text:
            hit.update(range(i, i + n))
            first = first or run
    return (len(hit) / len(w) if w else 0.0), first


def turns(path: Path) -> list[tuple[str, str, str]]:
    """(who, time, text) for typed messages and replies of a Claude Code or Codex log."""
    out = []
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if not isinstance(j, dict) or j.get("isMeta") or j.get("isSidechain"):
            continue
        who, m = j.get("type"), j.get("message")
        if who == "response_item" and isinstance(j.get("payload"), dict) and j["payload"].get("type") == "message":
            m = j["payload"]
            who = m.get("role")
        if who not in ("user", "assistant") or not isinstance(m, dict):
            continue
        origin = j.get("origin")
        if who == "user" and (isinstance(origin, dict) and origin.get("kind") not in (None, "human")
                              or j.get("promptSource") == "system" or j.get("turnOrigin") in ("task_notification", "scheduled", "system")):
            continue
        c = m.get("content")
        if isinstance(c, list):
            if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                continue
            c = "\n".join(b.get("text") or "" for b in c if isinstance(b, dict) and b.get("type") in ("text", "input_text", "output_text"))
        if isinstance(c, str) and c.strip() and not (who == "user" and (NOISE.match(c) or PROGRAM.match(c))):
            out.append((who, str(j.get("timestamp") or ""), c.strip()))
    return out


def find(a) -> int:
    if Path(a.out).exists():
        print(f"{a.out} exists and may hold points you wrote. Give another name, or move it away first.", file=sys.stderr)
        return 1
    files = []
    for p in map(Path, a.logs):
        if not p.exists():
            print(f"{p}: not there", file=sys.stderr)
            return 2
        files += sorted(p.rglob("*.jsonl")) if p.is_dir() else [p]
    known = ""
    for p in map(Path, a.skip_quoted_in or []):
        for f in ([p] if p.is_file() else sorted(p.rglob("*.md"))):
            known += f.read_text(encoding="utf-8", errors="replace") + "\n"
    moments, seen, quoted = [], set(), 0
    for f in files:
        mine, reply = [], ""
        for who, t, text in turns(f):
            if who == "assistant":
                reply = text
                continue
            day = t[:10]
            key = " ".join(words(text))[:200]
            if len(reply) >= a.min_reply and len(text) <= a.max_reaction and key not in seen and (not a.since or day >= a.since) \
                    and (not a.until or day <= a.until) and (not a.grep or re.search(a.grep, text, re.I)):
                seen.add(key)
                if known and shared(text, known)[1]:
                    quoted += 1
                else:
                    moments.append({"id": "", "time": t, "log": str(f), "kind": "", "before": mine[-4:], "reply": reply, "reaction": text, "point": ""})
            mine.append(text[:900])
            reply = ""
    moments.sort(key=lambda m: m["time"])
    if a.sample and a.sample < len(moments):
        moments = sorted(random.Random(a.seed).sample(moments, a.sample), key=lambda m: m["time"])
    for n, m in enumerate(moments, 1):
        m["id"] = f"m{n:03d}"
        print(m["id"], m["time"][:16], "|", " ".join(m["reaction"].split())[:110])
    Path(a.out).write_text(json.dumps(moments, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{len(moments)} moments from {len(files)} logs in {a.out}" + (f", {quoted} left out because they are quoted already" if quoted else ""))
    print('Keep those where a lesson makes a claim, write "kind" and "point" for each, delete the rest.')
    return 0


def pack(a) -> int:
    moments, out = json.loads(Path(a.moments).read_text(encoding="utf-8-sig")), Path(a.out)
    if not isinstance(moments, list) or not all(isinstance(m, dict) for m in moments):
        raise ValueError(f"{a.moments} is not a list of moments, see --help")
    if not 1 <= a.reps <= len(LETTERS) // 2:
        raise ValueError(f"--reps takes 1 to {len(LETTERS) // 2}")
    lessons = Path(a.lessons).read_text(encoding="utf-8")
    bad = []
    for n, m in enumerate(moments, 1):
        name = m.get("id") or f"number {n}"
        for field in ("reply", "reaction", "point"):
            if not str(m.get(field) or "").strip():
                bad.append(f"{name}: no {field}" + (" (say what counts before anything is predicted)" if field == "point" else ""))
        shown = "\n".join([*m.get("before", []), m.get("reply", ""), m.get("kind", "")])
        for text, limit, what in ((shown, 0.5, "the reaction shows in the visible part"), (lessons, 0.3, "the lessons quote this reaction")):
            part, run = shared(m.get("reaction", ""), text)
            if part >= limit:
                bad.append(f'{name}: {what} ({part:.0%} of its words, first "{run}")')
    if out.exists() and any(out.iterdir()):
        bad.append(f"{out} is not empty")
    if bad:
        print("Nothing written.\n" + "\n".join(bad))
        return 1
    order = moments[:]
    random.Random(a.seed).shuffle(order)
    key = {}
    for arm in ("without", "with"):
        for r in range(1, a.reps + 1):
            d = out / f"{arm}_{r}"
            (d / "moments").mkdir(parents=True)
            for n, m in enumerate(order, 1):
                k = f"{n:02d}"
                key[k] = {f: m.get(f, "") for f in ("id", "reaction", "point")}
                before = "\n".join(f"{i}. {t}" for i, t in enumerate(m.get("before", []), 1)) or "(none)"
                (d / "moments" / f"{k}.md").write_text(
                    f"# Moment {k}\n\nKind of work: {m.get('kind') or 'not stated'}\n\n## Their last messages, oldest first\n\n{before}\n\n"
                    f"## The assistant's reply they are looking at\n\n{m['reply']}\n\n## Their next message\n\n(hidden)\n", encoding="utf-8")
            if arm == "with":
                (d / "lessons.md").write_text(lessons, encoding="utf-8")
            (d / "prompt.md").write_text(PROMPT.format(lessons=WITH if arm == "with" else ""), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(order)} moments, {2 * a.reps} folders in {out}. Start one fresh session in each, without your own rules and memory, for example:")
    for d in sorted(p for p in out.iterdir() if p.is_dir()):
        print(f'  (cd "{d}" && claude -p "$(cat prompt.md)" --setting-sources project,local --allowedTools Read Write Glob)')
    print("Your account may be charged for them. Then: blind_test.py sheet", out)
    return 0


def sheet(a) -> int:
    d = Path(a.trial)
    key = json.loads((d / "key.json").read_text(encoding="utf-8"))
    runs, bad = {}, []
    for r in sorted(p for p in d.iterdir() if p.is_dir()):
        f = r / "predictions.json"
        if not f.exists():
            bad.append(f"{r.name}: no predictions.json")
            continue
        got = json.loads(f.read_text(encoding="utf-8-sig"))
        runs[r.name] = got if isinstance(got, dict) else {}
        bad += [f"{r.name}: no prediction for {k}, which is an entry with a text called main" for k in key
                if not isinstance(runs[r.name].get(k), dict) or not runs[r.name][k].get("main")]
    if bad:
        print("\n".join(bad))
        return 1
    if (d / "scores.json").exists():
        print(f"{d / 'scores.json'} exists. Delete it to begin again.")
        return 1
    rng, letters, scores, text = random.Random(), {}, {}, ["# Score each prediction: 2, 1 or 0\n\nWrite the numbers into scores.json. You are not told which arm a prediction comes from.\n"]
    for k in sorted(key):
        order = list(runs)
        rng.shuffle(order)
        letters[k] = dict(zip(LETTERS, order))
        scores[k] = {L: None for L in letters[k]}
        text.append(f"## {k}\n\nReally said: {key[k]['reaction']}\n\nA full hit contains: {key[k]['point']}\n")
        text += [f"- **{L}** {runs[r][k]['main']} ({runs[r][k].get('reason', '')})" for L, r in letters[k].items()] + [""]
    (d / "sheet.md").write_text("\n".join(text), encoding="utf-8")
    (d / "scores.json").write_text(json.dumps(scores, indent=1), encoding="utf-8")
    (d / "letters.json").write_text(json.dumps(letters, indent=1), encoding="utf-8")
    print(f"Read {d / 'sheet.md'}, fill in {d / 'scores.json'}, leave letters.json closed until then.")
    return 0


def result(a) -> int:
    d = Path(a.trial)
    key, scores, letters = (json.loads((d / f"{n}.json").read_text(encoding="utf-8")) for n in ("key", "scores", "letters"))
    empty = [f"{k}{L}" for k in scores for L, v in scores[k].items() if v not in (0, 1, 2)]
    if empty:
        print("Not scored with 0, 1 or 2 yet:", " ".join(empty))
        return 1
    groups = {"earned": [], "spoiled": [], "known": [], "missed": []}
    total = {"with": [0, 0], "without": [0, 0]}
    for k in sorted(scores):
        got = {"with": [], "without": []}
        for L, v in scores[k].items():
            got[letters[k][L].rsplit("_", 1)[0]].append(v)
        for arm in got:
            total[arm][0] += got[arm].count(2)
            total[arm][1] += len(got[arm])
        w, o = got["with"].count(2) / len(got["with"]), got["without"].count(2) / len(got["without"])
        groups["earned" if w > o else "spoiled" if w < o else "known" if o else "missed"].append((k, got))
    print("Full hits: with the lessons {} of {}, without {} of {}\n".format(*total["with"], *total["without"]))
    say = {"earned": "Hit more often with the lessons. Here they seem to carry something",
           "spoiled": "Hit less often with the lessons. Look at these first: which lesson led away, and where does it stop?",
           "known": "Hit just as often without them. General sense is enough, so this proves nothing about the lessons",
           "missed": "Never hit. Either a lesson is missing or lacks its condition, or the message was no reaction to the work"}
    for g, title in say.items():
        if groups[g]:
            print(f"{title} ({len(groups[g])}):")
            for k, got in groups[g]:
                print(f"  {k} with {got['with']} without {got['without']} | {' '.join(key[k]['point'].split())[:110]}")
            print()
    up, down = len(groups["earned"]), len(groups["spoiled"])
    n = up + down
    p = min(1.0, 2 * sum(comb(n, i) for i in range(max(up, down), n + 1)) / 2 ** n) if n else 1.0
    print(f"Moments decided by the lessons: {up} for, {down} against. A split at least this uneven comes up by chance in {p:.0%} of cases"
          + (", so the test does not separate the lessons from general sense." if p > 0.05 else "."))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find", help="moments where the person reacted, out of session logs")
    f.add_argument("logs", nargs="+")
    f.add_argument("--out", required=True)
    f.add_argument("--since", help="YYYY-MM-DD")
    f.add_argument("--until", help="YYYY-MM-DD")
    f.add_argument("--grep", help="keep only reactions that match this expression")
    f.add_argument("--skip-quoted-in", nargs="+", metavar="PATH", help="lessons and notes; reactions quoted there are left out")
    f.add_argument("--min-reply", type=int, default=250, help="shortest reply that counts as something to react to (default 250 characters)")
    f.add_argument("--max-reaction", type=int, default=500, help="longest reaction (default 500 characters)")
    f.add_argument("--sample", type=int, help="draw this many at random instead of listing all")
    f.add_argument("--seed", type=int, default=1)
    p = sub.add_parser("pack", help="hide the reactions and write one folder per arm")
    p.add_argument("moments")
    p.add_argument("--lessons", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--reps", type=int, default=1, help="sessions per arm (default 1)")
    p.add_argument("--seed", type=int, default=1)
    for name, text in (("sheet", "side by side, arm not shown"), ("result", "after scoring")):
        sub.add_parser(name, help=text).add_argument("trial")
    a = ap.parse_args()
    try:
        return {"find": find, "pack": pack, "sheet": sheet, "result": result}[a.cmd](a)
    except (OSError, ValueError, KeyError, re.error) as e:
        print(f"cannot go on: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
