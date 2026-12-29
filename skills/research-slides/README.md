# research-slides

Helps an AI assistant turn research into a talk that people can follow: what the listeners know at each point, which slide needs which, what to leave out, what the titles say, and how to change a deck without losing what others settled in it. It works on the content. Files, layout and export are left to a slide tool.

![An invented study as a first draft](assets/sample-deck/draft.png)

![The same study reworked](assets/sample-deck/reworked.png)

Above, what usually comes back for "make slides of this report". Below, the same invented study after the questions in this skill. The reasons for each change are in [references/sample-deck.md](references/sample-deck.md).

## When to use it

- A deck has to be planned, built, shortened or reviewed: check-in, results talk, conference, defence, class.
- "The slides feel disconnected." "It reads like a report." "There is nothing new in it." "Do we need this slide?"
- A script has to be written, or it no longer fits the slides.
- A deck that several people have worked on has to be tidied or reordered, or you want to know what somebody changed in it.

Something else fits better for one figure (`scientific-figures`), for a written report (`research-report`), for working out what the findings are (`findings-from-results`), and for a wording fix, which needs no skill.

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s research-slides -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself when a request is about a talk or a deck. By name: `/research-slides` in Claude Code, `$research-slides` in Codex.

**Needs:** nothing for the text. `decks.py` needs python-pptx, which `uv run` fetches; the contact sheets of the sample decks need LibreOffice and `pdftoppm`.

**Uses when they are there:** `pptx` (making and changing the file), `econ-slides` (a talk in LaTeX Beamer), `scientific-figures` for a single figure. [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## What a request and an answer look like

Request (translated; the invented deck is in `evals/moved-slides/files`, and `truoc` means before): "I moved two slides, on weight and on starving in the hive, up behind slide 9. Is the story still fine? Do not change the deck."

What the bundled comparison prints for it, shortened:

```
$ uv run scripts/decks.py evals/moved-slides/files/truoc.pptx evals/moved-slides/files/deck.pptx
MOVED     14 ->  10  Colonies that will die stop losing weight two weeks before
MOVED     15 ->  11  They starve with food in the hive, because the cluster is too small to reach it
POINTS TO A SLIDE  11: Combs on slide 14 in week 7: honey 10 cm from the bees
POINTS TO A SLIDE  12: The next slide turns to the second question
POINTS TO A SLIDE  15: The previous slide was about mites; this holds for both groups
```

Slide 14 is now slide 10, and the slide after 12 is another one.

The titles alone read smoothly in the new order, which is why such things are found on the day of the talk. What the program cannot see is left to the assistant: that the conclusion names the three signs "in the order in which they come", and that this is no longer so.

## What is in the folder

| Part | What it does |
|---|---|
| `SKILL.md` | The judgement: occasion, line of thought, what listeners know, background, results, titles, limits, script, living decks |
| `templates/storyline.md` | One line for each slide before there are slides: "after this they also know that ...", which later slide needs it, what shows it. Empty, and filled in for the sample deck |
| `assets/sample-deck/` | The two decks above as .pptx with speaker notes, native charts and shapes, contact sheets, and the script that builds them |
| `references/sample-deck.md` | Why each slide of the draft became what it is |
| `references/examples.md` | Short cases: the answer that comes first to mind, what it would do, what was better |
| `references/team-profile.md` | One team's conventions, kept apart from the advice. Replace it with yours |
| `references/for-a-class.md` | What changes when the talk is a lesson |
| `references/the-spoken-part.md` | A script or speaker notes, and what to do when the deck is longer than the time |
| `scripts/decks.py` | `uv run scripts/decks.py talk.pptx`: titles in show order with word counts. With two decks: what moved, went, came or was reworded, which numbers and pictures changed and where the old number still stands, which sentences point to another slide |

It changes nothing. When 3,400 became 3,900 on one slide, it shows both and names every other slide and note that still says 3,400. Words inside pictures, colours and positions are not seen.

## Where it comes from, and how far it was tested

From about eight months of one research group's decks: progress talks, a university seminar, conference talks and a class, with what the lead and the presenter said about them. Compared with published advice (Simon Peyton Jones on research talks, Jonathan Shewchuk on academic talks, Naegle's ten simple rules for slides), and narrowed where that advice, or a second deck of the same group, said something else.

- **`decks.py`** on two versions of a real deck of 145 and 173 slides: which slides went, came and moved, in 2.5 seconds. On a pair of ten slides with twelve planted changes it reports ten.
- **Three real requests,** once with and once without, scored by hand by somebody who knew which was which: 5.5 against 4 of 7, 7.5 against 7 of 9, 6.5 against 6.5 of 8. The advice for the first two had been written with these requests in view. So: no harm, perhaps a little help.
- **The sample decks** were looked at in LibreOffice, not in PowerPoint or Google Slides.
- **Not tried:** talks of an hour or more, posters, and whether listeners understand more.

## Making it yours

Put your team's conventions into `references/team-profile.md`: order the lead expects, title style, what goes to the appendix, language, source lines. If your room is not in the table of occasions, add a line: what they should be able to do when they leave, and what tends to spoil it. The sample deck and the storyline can be swapped for a study from your field, which helps more than another page of advice.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
