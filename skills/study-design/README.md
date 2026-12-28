# study-design

For the choices between a question and its first result: what to compare with what, which method and measure, against which baseline, with which values, in how many runs, and how much detail is enough.

It was made for studies that work with models, simulations and data that already exist, where nobody draws lots and the hard part is not the sample size. A design fails there in quieter ways: the comparison would have come out the same for anything else, the limit under test was never reached, the baseline already held the effect, or the number was borrowed from a place where it meant something different.

## What changes when it is used

| Instead of | You get |
|---|---|
| a plan that begins with the tool at hand | what the question requires of any method, and then which tool has it |
| "we used this value last time" | what the slot takes, whether the number moves the conclusion, and whose number it is |
| 80 runs "to separate all factors" | what you could write under each outcome, and the runs that no outcome needs left out |
| "this index makes sense" | the simplest case in which the index gets better while things get worse |
| five options with pros and cons | one, with the reason, what is given up and what would reopen it |

## When to use it, and when not

| You want to | Better |
|---|---|
| assign people, plots or samples to groups, or lay out many factors | `experimental-design` (K-Dense) |
| know how many you need, or the smallest effect you could see | `statistical-power` (K-Dense). It also simulates designs with repeats and groups |
| choose a test for data you have | `statistical-analysis` (K-Dense) |
| fix a plan in git so that nobody can doubt what came first | `prereg.sh` from science-superpowers |
| plan experiments for a machine-learning paper | `light-design` (Light-Science, in Chinese) |
| find the question itself | `research-direction` in this repository |
| know whether the model does what you think | `check-a-model` in this repository |

## Install and call

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/study-design ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/study-design ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill.

It opens by itself on requests such as "which value do I use here?", "do we need more runs?" or "can this comparison show it?". By name: `/study-design` in Claude Code, `$study-design` in Codex.

## An example

Request (the exercise `evals/playground-score`, translated):

> Our team made up a danger score to decide which playground equipment to repair first. The ward meets next week and there is money for three. Can we use the score, and which three?

The score multiplies three ratings from 1 to 5. From the answer (a real run, shortened and translated):

> **Not yet. Do not show the present table.** Bình rated "hard to see" the wrong way round for at least two items, so the most worrying one stands near the bottom. [...]
> **Three to repair:** the rope bridge, the climbing frame, the tube slide. The first is certain, the third the least so. **Fence off the bridge now and do not wait for the meeting.**
> **Two weaknesses remain when the ratings are put right.** A fault that is easy to see still hurts a child: the slide, which could kill, gets 10, less than the seesaw, which grazes (15). And the two raters never rated the same item. [...]
> Multiplying three ratings like this is known from industry (FMEA) and has been criticised for the first of these.

## The parts

| Part | What it is for |
|---|---|
| `SKILL.md` | the method, read by the assistant |
| `references/choosing-a-value.md` | one empty slot: finding a value, borrowing one, checking somebody's table of them |
| `references/a-measure-of-your-own.md` | when no measure in use fits, or somebody has made one up: need, grounds, tests, with one case carried through |
| `references/examples.md` | nine worked cases, each a design improved before anything ran |
| `templates/design-note.md`, `references/design-note-filled.md` | a note to fill before the first code, and one filled in, with the weak entry beside the better one |
| `templates/method-map.md` | one page for a study with several questions: which method answers which, and who used it for that |
| `scripts/try_measure.py`, `templates/measure_to_try.py` | the tests for a measure, and a complete example to start from |
| `evals/` | four exercises (in Vietnamese), with a list in English of what a good answer does |

**`try_measure.py`** tries a measure on thousands of cases and prints the simplest one on which it goes the wrong way. The example has a helpline that promises no wait beyond 20 minutes, and three ways to say how badly a day broke the promise. A part of the output:

```
$ python3 scripts/try_measure.py templates/measure_to_try.py

2. What must move it, and what must not
   a caller beyond the promise is served sooner: must go down
     mean excess        fails in 154 of 1732  <--
                        [53, 25] gives 19, [53, 17] gives 33
     excess per caller  holds in all 1732
     excess minutes     holds in all 1732
   five quick questions are added: must stay the same
     mean excess        holds in all 1732
     excess per caller  fails in 1732 of 1732  <--
                        [52, 1] gives 16, [52, 1, 0, 0, 0, 0, 0] gives 4.571
     excess minutes     holds in all 1732
```

"Average lateness of the late" sounds best of the three, and it goes from 19 to 33 when somebody is helped. Each of the three breaks one wish, and the reference shows in four lines that no measure can keep all of them. The script also moves your own settings, puts the measure beside those in use, and says when it merely follows the number of rows. For testing program code in this manner, the Python library `hypothesis` is the better tool.

## What it needs

Python 3.9 or later and nothing else.

## Where it comes from, and how far it was tried

Most of it was drawn from the corrections one researcher gave to an assistant while planning model studies, in both directions: too many runs and too much detail one day, too little care the next. Some rows and tests were added by the assistant and hold no such experience: the table on when a simple version will do, the advice to take the cheaper of two sound options, the rule of thumb for repeats. The page on measures rests on literature from testing in psychology, the economics of poverty, finance and machine learning, named at its end.

- `try_measure.py` was run on the example and on 56 real cases of one simulation study, where it showed at once that the average length of an event goes up when the mildest event is taken away.
- With and without the skill, two runs each on the playground exercise: 7.0 and 7.0 of 8 points with it, 5.5 and 6.5 without. The scorer counted one misleading statement in each answer with the skill and none in those without. Both kinds chose the same three items. Two runs cannot tell this from chance.
- In an earlier trial on two real tasks, with a full set of team rules loaded in every run, answers with and without the skill were about as far apart as two runs of the same kind.

Not tried: studies with people or animals, for which the tools named above are made.

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): `try_measure.py` missed two faults of a measure that show only in a rare corner, in five tries of five; the library Hypothesis found them in ten of ten, so the page on measures now calls it. The script stays for what Hypothesis does not do: setting a measure beside the established ones.

## Adapting it

`templates/design-note.md` is meant to be cut to what your team really reads. If your team has fixed conventions (a baseline, a set of years, a threshold), keep them in your own instruction file and leave the skill as it is.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
