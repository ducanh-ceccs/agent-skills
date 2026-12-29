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

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s learn-from-feedback -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens on requests such as "apply this everywhere" or "should this become a rule?". By name: `/learn-from-feedback` in Claude Code, `$learn-from-feedback` in Codex.

**Needs:** nothing.

The commands on this page start in the folder of the skill.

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
| `examples/front-desk/` | four moments and three lessons written by hand, to see what a blind test needs |
| `evals/` | three invented cases (two in Vietnamese) with the points a good answer meets |

The blind test in five steps (`references/check-understanding.md` has them in full): choose moments in which the person reacted to a piece of work; write down for each what a prediction has to contain; let fresh sessions predict the reaction, with the lessons and without; score them in mixed order; read the misses.

## Where it comes from, and how far it was tested

From several months of one researcher's corrections to AI assistants and from the meetings of a research group, read in their context. The order of remedies, from making a mistake impossible down to asking for care, is an old idea of quality engineering (poka-yoke).

- **It does not make an assistant foresee the person.** Sixteen real moments with the reaction hidden: 10 full hits of 32 with the lessons, 9 of 32 without. What the misses taught stands in `references/check-understanding.md`.
- **The museum labels above,** one session each: 11 of 11 points with it, about 9 without. A strong model does most of this unaided.
- **Not tried:** whether lessons corrected in this way do better, and whether people answer the cards as frankly as they correct work.

## Adapting it

- Comments in documents instead of chats: write the moments into the JSON of `examples/front-desk/moments.json` by hand.
- A team with a fixed place for rules: say so in your own instructions. The skill only asks that a lesson stands where people meet it while they work.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
