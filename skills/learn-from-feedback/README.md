# learn-from-feedback

For anyone who corrects the same things again and again, and for the assistant or colleague who is corrected.

## What it solves

A correction gets used in one of two wrong ways. Either only that spot is repaired, or the wording of the repair is copied everywhere and becomes a rule nobody asked for. This skill holds the judgement in between: what a remark cures, how far it reaches, what part of the "lesson" was added by the listener, why a mistake comes back although it was written down, and when there is nothing to write.

What changes when it is used: the search for the fault gets wider, the rule gets narrower or is not written at all, and the person who gave the feedback receives something they can check in a minute instead of their own words handed back.

## When to use it, and when not

- Somebody changed part of your work, and the rest should follow.
- Principles are to be drawn from meetings, comments or a year of remarks.
- The same mistake is back, or a list of rules has grown and is not followed.
- You want to know whether an assistant understood how you decide, or only found quotations.

| You want to | Better |
|---|---|
| carry out comments on one text | `revise-existing-text` |
| write the minutes of the meeting | `meeting-minutes` |
| judge whether the criticism is right | `scientific-critique` |
| turn code mistakes into tests and lint rules | [`retro` of mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| let the assistant learn your prose style from texts you corrected | `voice-builder` of [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback) (MIT) |

It does not store anything and has no authority over your rule files. Who may change them is for you to settle.

## Install

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/learn-from-feedback ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/learn-from-feedback ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill.

It opens on requests such as "apply this everywhere" or "should this become a rule?". By name: `/learn-from-feedback` in Claude Code, `$learn-from-feedback` in Codex.

## An example

A curator rewrote two museum labels and talked while doing it (`evals/museum-labels/`). The transcript holds traps: "forty words, not more" about the label on the pillar, "no Latin names" about a spoon, and a colleague's "she always wants a question at the start". Asked for something to send her, a session with the skill rewrote four labels she had not touched, with a line of reason under each (shortened):

> **Baptism dress.** The hem was let down four times. Eleven children of one family wore this dress. Cotton, about 1890. Gift of the Marti family.
> *No question, because the hem says enough.*
>
> **Portrait of a man.** Nobody knows who he is, or who painted him. Oil on wood, about 1700. Bought in 1951.
> *We did not open with "Who is this man?", because we could not answer it.*
>
> Would you have written any of these differently? A "yes" or a "no, because ..." for each is enough.

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about five pages. The table "Widen the fault, not the repair" is the core |
| `references/check-understanding.md` | how to check that a lesson was understood: with the person, and against past reactions |
| `references/from-guidance-to-work.md` | from what a lead said in a meeting to work in an order |
| `references/examples.md` | nine worked cases |
| `templates/lesson-card.md` | one lesson in a form that can be answered with "yes" or "no, because", with a filled example |
| `scripts/blind_test.py` | a test of written lessons against past reactions, in four steps |
| `examples/front-desk/` | four moments written by hand, to see the format |
| `evals/` | three invented cases (two in Vietnamese) with the points a good answer meets |

The blind test, step by step:

```
$ python3 scripts/blind_test.py find ~/.claude/projects/my-project --out moments.json --sample 30
$ python3 scripts/blind_test.py pack examples/front-desk/moments.json --lessons examples/front-desk/lessons.md --out trial
4 moments, 2 folders in trial. Start one fresh session in each, without your own rules and memory, for example: ...
$ python3 scripts/blind_test.py sheet trial      # after the sessions; writes sheet.md and an empty scores.json
$ python3 scripts/blind_test.py result trial     # here from a real trial with 16 moments
Full hits: with the lessons 10 of 32, without 9 of 32
...
Moments decided by the lessons: 2 for, 1 against. A split at least this uneven comes up by chance in 100% of cases,
so the test does not separate the lessons from general sense.
```

`find` reads the session logs of Claude Code and Codex. What it writes is private conversation, so keep it out of shared folders. The script starts no sessions and changes nothing but the folder you name.

## What it needs

Python 3.9 or later, standard library only. Claude Code or Codex for the sessions of the blind test.

## Where it comes from, and how far it was tried

The judgement comes from several months of one researcher's corrections to AI assistants and from the meetings of a research group, read in their context. The order of remedies, from making a mistake impossible down to asking for care, is an old idea of quality engineering (poka-yoke).

- **The blind test on real reactions** was run once. The lessons written up in these skills did not predict the person better than no lessons (10 against 9 full hits of 32). `references/check-understanding.md` says what was learned from that, and which mistakes in setting up such a test to avoid.
- **The museum labels:** one session with the skill met all 11 points of the key, one without met about 9. Read by one person who knew which was which, one run each. A strong model does most of this unaided.
- **Not tried:** whether a set of lessons corrected after a blind test predicts better, and whether people answer cards as frankly as they correct work.

## Adapting it

- Comments in documents instead of chats: write the moments into the JSON of `examples/front-desk/moments.json` by hand.
- A team with a fixed place for rules: say so in your own instructions. The skill only asks that a lesson stands where people meet it while they work.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
