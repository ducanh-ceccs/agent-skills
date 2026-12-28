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

## Install and call

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/research-slides ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/research-slides ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill. It opens by itself when a request is about a talk or a deck. By name: `/research-slides` in Claude Code, `$research-slides` in Codex.

## What a request and an answer look like

Request (translated; the invented deck is in `evals/moved-slides/files`, and `truoc` means before): "I moved two slides, on weight and on starving in the hive, up behind slide 9. Is the story still fine? Do not change the deck."

What the bundled comparison prints for it, shortened:

```
$ python3 scripts/compare_decks.py evals/moved-slides/files/truoc.pptx evals/moved-slides/files/deck.pptx
MOVED (shown slides, the fewest that explain the new order)
  14 -> 10  Colonies that will die stop losing weight two weeks before
  15 -> 11  They starve with food in the hive, because the cluster is too small to reach it
POINTERS TO FOLLOW
  11, slide: "...Combs on slide 14 in week 7: honey 10 cm from the bees."  <- was Colonies that will die ...: now at 10
LOOKS AHEAD OR BACK: STILL TRUE?
  12, slide: "...Why the peak comes in week 7 is taken up later, with the weight before each loss."
SLIDE NUMBERS TYPED BY HAND AND OUT OF ORDER
  at position 11 stands 15, 12 stands 10
LISTS TO READ AGAIN AGAINST THE NEW ORDER
  2  Outline ... 7  Tests for question 2 ... 19  Conclusions
```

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
| `scripts/deck_outline.py` | `python3 scripts/deck_outline.py talk.pptx`: titles in show order with word counts, missing and repeated titles. `--shown` leaves out hidden slides, `--terms "dwell time,ward B"` says where the room first meets a word |
| `scripts/compare_decks.py` | `python3 scripts/compare_decks.py before.pptx after.pptx`: what moved, went, came or was reworded, which numbers changed and where the old one still stands, what only the dropped slides held, which sentences now point to the wrong slide |

Both scripts read .pptx and the .tex source of Beamer talks and change nothing. When 3,400 became 3,900 on one slide, the comparison shows both and lists every other slide and note that still says 3,400. Numbers inside charts and pictures are not seen.

## What it needs

Python 3.9 or later, nothing else, for the two scripts. Rebuilding the sample decks needs python-pptx, and LibreOffice with `pdftoppm` for the contact sheets.

It goes well with a tool that makes the file: the `pptx` skill of Anthropic's document skills for building and checking .pptx files, or a Beamer skill for LaTeX. The published `academic-pptx` skill (Gabberflast, MIT) has compact rules for type sizes, citations and timing. It gives one fixed order of sections, which this skill does not.

## Where it comes from, and how far it was tested

The advice comes from about eight months of one research group's decks: progress talks, a university seminar, conference talks and a class, with what the lead and the presenter said about them. It was compared with published advice on talks (Simon Peyton Jones on research talks, Jonathan Shewchuk on academic talks, Naegle's ten simple rules for slides), and narrowed where that advice, or a second deck of the same group, said something else.

What was tried in December 2026:

- `compare_decks.py` and `deck_outline.py` on eleven real decks of 11 to 205 slides (web exports without title placeholders, program-built files, Beamer sources). On two versions of one deck, two days apart, the comparison took under a second and found, among a page of moves, two sentences on slides and several in the notes that pointed to slides no longer there. The list of words that "first met" the listeners on a dropped slide also holds harmless ones.
- Three real requests, each answered once with the skill and once without, by the same model, scored by hand against a list written before the answers: is this background slide needed, 5.5 against 4 of 7; I moved two slides, is the story still fine, 7.5 against 7 of 9; is the flow fine now, 6.5 against 6.5 of 8. The person scoring knew which was which, one run each, and the advice for the first two had been written with these requests in view. So: no harm, perhaps a little help, and a strong model does much of this unaided. In the last case both answers proposed a new order for the whole deck where a few merges had been enough; a paragraph on that was added afterwards and not tested.
- The sample decks pass a schema check and were looked at slide by slide in LibreOffice, not in PowerPoint or Google Slides.

Not tested: decks in languages written without spaces, talks of an hour or more, posters, and whether listeners understand more. The advice comes from one group in one field, with mostly technical listeners.

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): of 12 changes between two versions of a deck `compare_decks.py` reported 7 and slidediff 10, among them those inside charts, pictures and notes, so it is now called when it is installed. What the change had broken (an old number still standing in three places, an explanation that went with a dropped slide, a pointer to the wrong slide) was reported only by ours.

## Making it yours

Put your team's conventions into `references/team-profile.md`: order the lead expects, title style, what goes to the appendix, language, source lines. If your room is not in the table of occasions, add a line: what they should be able to do when they leave, and what tends to spoil it. The sample deck and the storyline can be swapped for a study from your field, which helps more than another page of advice.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
