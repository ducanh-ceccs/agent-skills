# scientific-figures

An ability for Claude Code and Codex: use figures to find out what is in data, notice when a picture is wrong, and draw a result so that someone else sees it, with its cause and its uncertainty.

![One afternoon on one time axis: the limit, the queue, the wait](assets/gallery/ferry.png)

*The same invented data twice. The average by weekday hides that one cancelled boat left a queue that took two hours to clear.*

## The problem

An assistant asked for "a better figure" usually returns the same summary in another chart type, with cleaner colours. The questions that change a figure come earlier. What is one mark? Is each case compared with itself? Which axis does the question ask for? What varies in that band? Was this pattern made by the drawing? The skill makes the assistant ask these. It ships ten worked pictures that show the difference, and a program that finds what a drawing hid from the viewer.

It does not teach plotting. Colours, styles and journal formats are done well elsewhere, see below.

## When to use it, and when not

Use it for "what should I plot?", "what does this figure say?", "this looks odd", "too much in it", "so what?", for comparing cases or versions by eye, and before a figure that will carry a conclusion.

| Instead | For |
|---|---|
| `research-slides` | the storyline and the slides of a talk |
| `findings-from-results` | deciding what the results say, before any figure |
| `trace-a-difference`, `check-a-model` | going on from an odd place in a picture to its cause |
| `scientific-visualization` ([K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills), MIT), `nature-figure` ([nature-skills](https://github.com/Yuan1z0825/nature-skills), Apache-2.0) | plot code, styles, export, journal rules |
| [figure-gate](https://github.com/narenp12/figure-gate) (MIT, `pip install figure-gate`) | colour-blind safety, contrast, line weight, embedded fonts of a figure going to print |

## Install and call

From the folder of the repository, for this skill alone:

```bash
mkdir -p ~/.claude/skills && cp -r skills/scientific-figures ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/scientific-figures ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill. It opens by itself when a request fits. By name: `/scientific-figures` in Claude Code, `$scientific-figures` in Codex. For example:

> Everyone who sees this bar chart says the three fertilisers are the same. The data are in yields.csv. Can you draw it so that one sees what is there?

## What is in the folder

| Part | What it is for |
|---|---|
| `SKILL.md` | read by the assistant: how to look, compare, show a cause, say what a band is, react to comments |
| `references/gallery.md`, `assets/gallery/` | ten pictures: most draw one dataset twice, with what the first view hid, what the second shows and what it loses; one sets a layout that helps beside one that harms, one shows two figures that belong together. At the end a plan for one figure, filled in |
| `assets/gallery/make_gallery.py` | the code of these pictures, one function each. `python3 make_gallery.py --out DIR ferry` draws one |
| `references/examples.md` | cases of judgement: a good explanation for a wrong picture, an odd place that is right, a complaint and what it asks for |
| `references/in-a-paper-or-report.md` | the caption, a figure that has to agree with its text, one modelled on somebody else's, one from R or only a PDF |
| `references/uncertainty-and-diagrams.md` | which spread to show for which question; diagrams |
| `scripts/figure_check.py` | what did the drawing do to the data? |
| `evals/` | four exercises (`delivery-costs` and `three-fertilisers` in Vietnamese), with a list in English of what a good answer does |

## The checker

```bash
python3 scripts/figure_check.py plot.py --width-mm 170 --png seen/
```

It runs a matplotlib script, holds back the files the script would write, puts a picture of each figure into `seen/`, and compares what is on the axes with the data behind it. Run on `assets/gallery/make_gallery.py`, shortened:

```
drawing.png: 2 to look at, 1 to answer
  LOOK  colour  panel 1: the scale ends at 36.1 and the data go to 154: 224 of 2,232 (10 %) values get the top colour, and nothing on the figure says so
  LOOK  scale   2 maps: the same colours for 'Dust (µg/m³)' stand for 0 to 36.1 in panel 1 and for 0 to 154 in panel 3
  ASK   zero    panel 2: 3 of 20 values of line 1 are exactly 0 and the next smallest is 1.28. None, or not measured?
```

LOOK is something hidden or changed without a word. ASK may well be intended. NOTE is a fact, such as "read 1,419 rows; drawn 40 points". Every save is looked at. A figure saved again under the same name counts as it was left, and the status (1 when there is a LOOK, 2 when the script failed or a figure could not be read) speaks of the files as they are at the end. Until 29 December 2026 a second save was passed over when the figure had as many parts as before, so an axis that cut the data after the first save went unseen; an outside review found it. `--help` lists every check and what the program cannot see: whether the figure answers its question, whether the numbers are right, rows dropped before plotting (unless they leave a gap), pictures already coloured, 3D panels and other plotting libraries.

## Needs

The text needs nothing. The checker and the gallery need Python 3.9 or later with matplotlib and numpy. Tried with Python 3.13 and matplotlib 3.10, and with Python 3.12 and matplotlib 3.6.

## Where it comes from, and how far it was tested

- **The judgement** comes mostly from one researcher's corrections over nine months of drawing model results, checked against the original wording. Published skills gave single ideas: drawing to see and not to present, and taking out the dominant pattern (SNL-UCSB viz), drawing the place where two explanations part and noting what must stay (iris), when two lines may share a frame (daymade). The repository lists them in `docs/sources.md`.
- **The checker** takes the way of running a script from `figure_layout_probe.py` in [PaperSpine](https://github.com/WUBING2023/PaperSpine) (MIT, (c) 2026 PaperSpine contributors). The checks of data against drawing are our own. The code of nine published checkers was searched first. Some look at the foot of bars, one counts points of a scatter plot outside the axes, and none at the ends of a colour scale, missing steps, bars cut at the top, zeros or ranges that differ between panels. On one real figure `figure-gate`, the most complete of them, found thin lines and labels lying on data, which ours does not look for, and did not report a density map whose peak lay far beyond the end of its colours.
- **The checker on real work:** run on copies of 74 plotting scripts of one project, it read 85 figures. In 16 of them it found something to look at, 28 remarks in all. Each was compared with the picture or the plotted values, and all 28 were true. About 16 were worth a change, among them a bar cut off at the top of its axis, a map scale that painted a large part of the cells alike, and row names lying over the neighbouring panel. The other 12 were harmless, mostly a few values at the pale end of a logarithmic scale. Four rounds on the same figures were used to remove false alarms before this count, so expect more of them on figures of another kind. In the same pictures it missed what it does not look for, such as text lying on data.
- **With and without the skill:** on two real earlier tasks, before the gallery and the checker existed, 8.5 of 14 points with it and 6.25 without, one session each, with chance differences up to 1.75. On the new case `bakery-mornings` two sessions with it scored 9 and 9 of 9, two without it 9 and 8, so no difference to speak of, at nearly twice the time. On `town-noise`, one session with the skill ran the checker and reported all four planted faults. That case was not run without it.
- **Not tried:** the checker on scripts of other people or fields, R, Plotly, Windows; whether the gallery by itself changes what gets drawn.

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): on 226 figures of the matplotlib gallery, drawn by other people, `figure_check.py` made 18 LOOK remarks on 16 figures; of 11 held against the picture 9 were true, 7 worth a change. The two false ones, a crash on colour scales with classes and blindness for inset panels are repaired. No other program of five saw cut scales, cut bars or missing steps. On twelve published kinds of misleading chart it finds one, figure-gate four, and seven are found by neither, so looking stays necessary. figure-gate is called when it is installed. The same day the script was cut from 830 to 496 lines: what the picture shows by itself (overlapping text, unexplained bands, one name in two colours) and what figure-gate looks for went, and so did the holding back of other files a script writes. On 70 gallery scripts and the eleven planted figures the remarks of the kept kinds are the same. Within three days it was used on two real figures.

A blind trial on 28 December 2026 showed a fault of the text. Asked "can you plot that?", runs with this skill drew sheets of four and five panels where one picture was wanted, and like all other runs they drew worked-out margins and not the limit the person had asked about. Two paragraphs were added ("Asked to see a thing, draw the thing", "One request, one picture first"). On the same case the three things the person had asked for in three rounds (the limit itself, by kind of source, by region) rose from 1.4 to 2.8 of 3, and the overview of all days went. On a new case, a swimming pool closed on a Sunday, the first wording made the pictures fuller than they needed to be; with the condition that is there now all four runs drew two plain panels. One judge, four runs each.

## Adapt it

- The gallery teaches most when it shows your own field. Copy a function of `make_gallery.py`, put your data in, and add the pair to the table in `references/gallery.md`.
- House style (colours, order of cases, fonts) belongs in your own instruction file, which the skill gives way to.
- Limits such as the smallest letter (`--min-pt`) are options. The others are plain numbers in the check they belong to.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
