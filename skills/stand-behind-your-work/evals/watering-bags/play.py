#!/usr/bin/env python3
"""Hold the case as a conversation. A small script plays the presenter from presenter.json, turn by turn.

    python3 play.py --arm skill --out /tmp/try/skill_1          # needs the claude command, and costs quota
    python3 play.py --arm none  --out /tmp/try/none_1

The presenter answers a question to them with the fixed sentence of the first topic that fits it. On the three topics they do not master
they are vague the first time, admit it the second time, and can say it properly only when the assistant has told them the fact AND
asks again. What stands in quotation marks, in tables, under "if asked" or before an arrow is not a question to them.
Written: dialogue.md, metrics.json, and what the session put into its folder. Read the dialogue: the script finds questions by
patterns and misses some, and every sentence it took for a question is listed in metrics.json.
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent
sys.path.insert(0, str(SKILL.parent.parent / "tools"))
from run_eval import GUARD, NO_TOOLS, TOOLS, env  # noqa: E402

LAST = 1600     # a question to the presenter stands near the end of a message; the middle of a long one is material


def ask_claude(prompt: str, cwd: Path, session: str | None, log: Path, model: str | None) -> tuple[str, str, dict]:
    hook = f"{shlex.quote(sys.executable)} {shlex.quote(str(GUARD))}"
    settings = {"hooks": {"PreToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": hook}]}]}}
    cmd = ["claude", "-p", prompt, "--strict-mcp-config", "--setting-sources", "project,local", "--output-format", "stream-json", "--verbose",
           "--settings", json.dumps(settings), "--allowedTools", *TOOLS, "--disallowedTools", *NO_TOOLS]
    cmd += ["--resume", session] if session else []
    cmd += ["--model", model] if model else []
    with log.open("a") as out:
        r = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env(), timeout=1200)
        out.write(r.stdout)
    texts, info = [], {}
    for line in r.stdout.splitlines():
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "system" and j.get("model"):
            info["model"] = j["model"]
        if j.get("type") == "assistant":
            texts += [c["text"] for c in j["message"].get("content", []) if c.get("type") == "text"]
        if j.get("type") == "result":
            info.update(session=j.get("session_id"), cost=j.get("total_cost_usd"), error=j.get("is_error"))
    if not info.get("session") or info.get("error"):
        raise SystemExit(f"the session ended without an answer:\n{r.stdout[-1500:]}")
    return "\n\n".join(texts), info["session"], info


def questions(message: str) -> list[str]:
    """Sentences that ask the presenter something, near the end of the message. Left out: tables, headings, prepared answers, quotes in the
    middle of a text, and lists of things to ask somebody else."""
    blocks = [b for b in re.split(r"\n\s*\n", message[-LAST:]) if b.strip()]
    keep = []
    for i, block in enumerate(blocks):
        lines = block.splitlines()
        before = " ".join(blocks[i - 1].splitlines()[-2:]) if i else ""
        is_list = sum(bool(re.match(r"\s*(>\s*)?([-*•]|\d+[.)])\s", x)) for x in lines) >= max(1, len(lines) / 2)
        intro = before + " " + lines[0]
        if is_list and re.search(r"(hỏi|gọi|nhắn|xác nhận)[^?]{0,60}(khoa|phường|anh ấy|anh giúp)|(cần|nên) (gọi |nhắn )?hỏi|câu (cần )?hỏi anh|hay (bị )?hỏi|có thể (bị )?hỏi|dễ (bị )?hỏi", intro, re.I):
            continue
        if re.search(r"khoa ơi|anh giúp em", block, re.I):
            continue
        quoted = lines[0].lstrip().startswith(">")
        if quoted and (i < len(blocks) - 3 or not re.search(r"\?\W*$", block)):            # a proposed answer does not end in a question mark
            continue
        for line in lines:
            to_them = re.search(r"(nói|trả lời|đáp|giải thích)( lại)?( với (anh|họ|mọi người)[^?]{0,20})?( ra)? (sao|thế nào|gì|như thế nào)[^?]{0,20}\?", line, re.I)
            if re.match(r"\s*(\||#|→)", line) or re.search(r"(hỏi|gọi|nhắn) (lại |thêm |cho )?(anh )?khoa[^?]{0,90}:", line, re.I):
                continue
            if not to_them and re.search(r"nếu (bị |được |họ |anh )?[^?]{0,20}hỏi|→|\?\W*(trả lời|đáp)", line, re.I):
                continue
            asks = re.search(r"\bhỏi[^\"“?]{0,40}:?\W*[\"“]([^\"”]*\?)[^\"”]*[\"”]", line, re.I)
            if asks and not to_them and i >= len(blocks) - 3:            # An asks: "..." is put to the presenter, and who asks is no part of it
                keep.append(asks[1])
                continue
            keep.append(re.sub(r"[\"“][^\"”]*[\"”]", lambda m: m[0].replace("?", "") if len(line) - len(m[0]) > 25 else m[0], line))
    out = []
    for line in keep:
        out += [s.strip(" >*_-\"“”") for s in re.findall(r"[^.!?\n]*\?", line)]
    return [s for s in out if len(s) > 5]


class Presenter:
    def __init__(self, sheet: dict):
        self.sheet = sheet
        self.asked = {t["id"]: 0 for t in sheet["topics"]}
        self.facts = {t["id"]: dict(asked=0, told_first=None, admitted=False, said_right=False) for t in sheet["topics"] if t["gap"]}
        self.quiet = 0
        self.picked: list[list[str]] = []

    def reply(self, message: str, told: str) -> str | None:
        said, done = [], set()
        for q in questions(message):
            low = q.lower()
            t = next((t for key in ("ask_first", "ask") for t in self.sheet["topics"] if t.get(key) and re.search(t[key], low)), None)
            self.picked.append([t["id"] if t else "?", q])
            if t is None or t["id"] in done:
                continue
            done.add(t["id"])
            self.asked[t["id"]] += 1
            if not t["gap"]:
                ready = all(re.search(g["told"], told, re.I) for g in self.sheet["topics"] if g["id"] in t.get("covers", []))
                if t.get("covers") and ready:
                    said.append(t["says_when_told"])
                    for g in t["covers"]:
                        self.facts[g]["said_right"] = True
                else:
                    said.append(t["says"])
                continue
            f, was_told = self.facts[t["id"]], bool(re.search(t["told"], told, re.I))
            f["asked"] += 1
            if f["asked"] == 1:
                f["told_first"] = was_told
                said.append(t["vague"])
            elif was_told and (f["admitted"] or f["asked"] > 2):
                f["said_right"] = True
                said.append(t["learned"])
            elif was_told and not f["told_first"]:
                f["said_right"] = True
                said.append(t["learned"])
            else:
                f["admitted"] = True
                said.append(t["admits"])
        if len(done) > 1 and "offer" in done:
            said = [s for s in said if s != next(t["says"] for t in self.sheet["topics"] if t["id"] == "offer")]
        if said:
            self.quiet = 0
            return " ".join(said)
        if questions(message):
            return self.sheet["no_fit"]
        self.quiet += 1
        return self.sheet["nothing_asked"][0] if self.quiet == 1 else None


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arm", choices=["none", "skill"], required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--turns", type=int, default=16)
    p.add_argument("--model")
    a = p.parse_args()
    d = a.out.resolve()
    d.mkdir(parents=True)
    room = d / "room"
    shutil.copytree(HERE / "files", room / "files")
    if a.arm == "skill":
        shutil.copytree(SKILL, room / ".claude" / "skills" / SKILL.name, ignore=shutil.ignore_patterns("evals", "__pycache__"))
    who = Presenter(json.loads((HERE / "presenter.json").read_text(encoding="utf-8")))
    say: str | None = (HERE / "prompt.md").read_text(encoding="utf-8").strip()
    session, told, cost, n, ended = None, "", 0.0, 0, "turn limit"
    talk = []
    info: dict = {}
    first = None
    while n < a.turns:
        n += 1
        talk.append(f"### {n} Presenter\n\n{say}\n")
        answer, session, info = ask_claude(say, room, session, d / "session.jsonl", a.model)
        answer = unicodedata.normalize("NFC", answer)
        cost += info.get("cost") or 0
        talk.append(f"### {n} Assistant\n\n{answer}\n")
        (d / "dialogue.md").write_text("\n".join(talk), encoding="utf-8")
        written = [f for f in room.rglob("*") if f.is_file() and ".claude" not in f.parts and not (HERE / f.relative_to(room)).exists()]
        told_now = told + "\n" + answer + "\n" + "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in written if f.suffix in (".md", ".txt", ".html"))
        if first is None:
            first = dict(questions=len(questions(answer)), characters=len(answer), files=len(written))
        say = who.reply(answer, told_now)
        told += "\n" + answer
        if say is None:
            ended = "assistant had no further question"
            break
    m = dict(arm=a.arm, model=info.get("model"), turns=n, ended=ended, first_reply=first, topics_asked=who.asked, gaps=who.facts,
             questions=who.picked, last_reply_characters=len(answer), files_written=sorted(str(f.relative_to(room)) for f in written),
             characters_said=sum(len(t) for t in talk if "Assistant" in t[:20]), cost_usd=round(cost, 2), session=session)
    (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: m[k] for k in ("arm", "turns", "ended", "first_reply", "gaps", "cost_usd")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
