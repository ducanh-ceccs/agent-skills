# agent-skills

Twenty-one skills for doing research with an AI assistant and for the documents a research team writes every week. They work in Claude Code and Codex.

They hold what an assistant does not bring by itself: the judgement one team built up by being corrected, such as when a comparison can carry a claim, what counts as a finding, how far to change a text that belongs to someone else. Where a program does a job more reliably than reading, the skill ships a small script. Where a published skill already does a job well, this repository points to it and does not repeat it.

Each skill stands alone and can be installed by itself. There is no fixed order and no skill calls another. A task may need one of them, several, or none.

## The skills

| Skill | The problem it takes on | Ships besides the text |
|---|---|---|
| **Thinking about the research** | | |
| `research-direction` | A question grows out of the results one happens to have, or every option on the table is the safe one | a way to check earlier work, a card for ideas set aside |
| `study-design` | A comparison cannot carry the claim, or a value is borrowed without asking what it stood for | a design note to fill before the first code, with a table of rival explanations |
| `learn-from-literature` | A paper is cited, and nothing is learned from how it asked, designed and showed | `pdf_find.py`: find a phrase in PDFs or text files, with page or line. Notes on reading notes and the record of a review |
| `scientific-critique` | A claim is accepted or attacked without checking, and one's own work is defended or given up by reflex | two briefs for an independent reviewer, a procedure for a complete check |
| `findings-from-results` | Many numbers and charts, no understanding. "No difference" written without evidence | notes on exploring, and on what a calculation leaves open |
| **Models, results and what was done before** | | |
| `check-a-model` | A model runs without error and does something other than what one thinks | |
| `trace-a-difference` | Two results that should agree do not, or nobody knows where a number came from | `gap.py`: take the gap between two tables apart. `stamp.py`: record what a result was made from |
| `build-on-past-work` | Work is done twice, or an old decision is silently reopened or silently obeyed | `sessions.py`: list past assistant sessions and show where one stopped |
| `learn-from-feedback` | A correction is applied to one line, or grows into a rule nobody follows | |
| **Working alone, and over a long time** | | |
| `carry-work-through` | Work handed back half done or run past what was asked, and "done" said without a check that was at hand | worked cases |
| `keep-work-on-course` | Long work that drifts from its question, forgets what the person said, and cannot say where it stands | worked cases |
| `run-a-batch` | A batch of long computations whose true state nobody can tell: finished, dead, stuck, or run twice | `batch_status.py`: done, running, failed, missing, the rate and an estimate of the end |
| **Showing and telling** | | |
| `scientific-figures` | A figure is drawn to look finished before anyone has looked at the data with it | notes on uncertainty and diagrams |
| `research-slides` | Slides that are a report cut into pages | `deck_outline.py`: the titles of a .pptx in order, with what stands out |
| `explain-clearly` | An explanation that is correct and that the other person cannot use | |
| `answer-people` | A reply that answers the words and misses what the sender needs | |
| **Documents** | | |
| `meeting-minutes` | Minutes nobody can act on, or an agenda that hides the decisions to take | one team's profile to replace with yours, notes for long recordings |
| `daily-report` | An update that reads like a diary | `sessions.py`: what was asked through the day |
| `research-report` | A report that follows the order of the work and not the argument | `in_source.py`: are the quotations and numbers in the sources. `prose_check.py`: placeholders, broken tables and links |
| `research-manuscript` | A draft only its authors can follow | before-and-after cases |
| `revise-existing-text` | A text with an owner comes back changed more than was asked | `apply_edits.py`: replacements that refuse to half-apply. `kept_facts.py`: numbers, citations and negations that changed |

One paragraph on each skill, with what it learned from others, what is its own and what has been tested, is in [docs/skills.md](docs/skills.md).

## How the parts fit

A skill folder holds up to five things, and each has one job.

- `SKILL.md` is read when the task calls for it. It holds judgement: what to ask, in which order, and why. It stays under 200 lines so that reading it is cheap.
- `references/` are opened at one step, when that step comes. Worked cases, a deeper method.
- `templates/` are filled in. A design note, a brief for a reviewer.
- `scripts/` do what a program does better than reading: compare two tables, list what an edit changed, find a phrase in a PDF. Each has a test file beside it and says in its first lines what it cannot tell you.
- `evals/` are invented cases with the answer a good assistant would give. `tools/run_eval.py` runs them with and without the skill.

The skills do not depend on an instruction file of yours. If you keep one, let it hold what applies everywhere (what the assistant may do, how sure a claim has to be) and leave the how-to here, where it costs context only when it is used. [docs/design.md](docs/design.md) says how the skills are written and how to adapt them.

## What to take from others

For the technical side good skills and tools exist. Use them alongside.

| For | Use | Together with |
|---|---|---|
| Plot code, colours, axes, export | [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills) `scientific-visualization`, or `nature-figure` from [nature-skills](https://github.com/Yuan1z0825/nature-skills) | `scientific-figures` |
| Checking a finished figure by program | `nature-figure/scripts/audit_figure_collisions.py` and `audit_pdf_text.py` (text on text, off the page, too small); `preflight.py --checks` from [iris](https://github.com/JLSteenwyk/iris) (a number printed on the figure against the data); `pdffonts` (a font that was replaced). Tried on one invented figure with planted faults: they found all of them | `scientific-figures` |
| Slide, document, spreadsheet and PDF files | [Anthropic](https://github.com/anthropics/skills) `pptx`, `docx`, `xlsx`, `pdf` | `research-slides`, `research-report` |
| Reading one paper closely, claim by claim | `nature-paper-xray` from nature-skills | `learn-from-literature` |
| Finding papers, checking references, systematic reviews | K-Dense `paper-lookup`, `citation-management`, `literature-review` | `learn-from-literature` |
| Assigning units, sample size, statistical tests | K-Dense `experimental-design`, `statistical-power`, `statistical-analysis` | `study-design`, `findings-from-results` |
| Fixing an analysis plan before the results, with an audit from git | `prereg.sh` from [science-superpowers](https://github.com/K-Dense-AI/science-superpowers) | `study-design` |
| Units and measurement uncertainty | K-Dense `uncertainty-and-units` | `check-a-model` |
| Pipelines whose stages are rerun often, large data | Make, Snakemake, DVC, DataLad | `trace-a-difference` |
| A full reader for broken-off Claude Code sessions | `read-claude-code-history` from [daymade](https://github.com/daymade/claude-code-skills) | `build-on-past-work` |
| Journal formats, what goes in the main text, replies to reviewers | `nature-shared` and `nature-response` from nature-skills | `research-manuscript` |
| Citation keys against entries in LaTeX, changes shown word by word | `pandoc --citeproc` warnings, `latexdiff`, `git diff --word-diff` | `research-manuscript`, `revise-existing-text` |

Some K-Dense skills tell the assistant to add the publisher's own paper to your references. Cite it only if you want to.

For five skills there are close alternatives, worth a look if they fit your work better: `light-design` and `light-analysis` from [Light-Science](https://github.com/Light0305/Light-Science) (in Chinese, built around a project folder with fixed files, and the stronger base for experiments with subjects or machine-learning benchmarks) for `study-design` and `findings-from-results`; `nature-writing` from nature-skills for `research-manuscript`; [Karthik's collection](https://github.com/skthewimp/karthik-data-visualization-skill) and [viz](https://github.com/SNL-UCSB/data-visualization-skill) for `scientific-figures`; [academic-pptx](https://github.com/Gabberflast/academic-pptx-skill) for `research-slides`.

## Install, update, adapt

Link the skill folders you want into the skills folder of the tool:

```bash
git clone https://github.com/ducanh-ceccs/agent-skills && cd agent-skills
for s in skills/*/; do n=$(basename "$s"); ln -s "$PWD/skills/$n" ~/.claude/skills/$n; ln -s "$PWD/skills/$n" ~/.codex/skills/$n; done
```

To update, `git pull`. The links follow. To use one skill only, link that folder. The scripts need Python 3.9 or later and nothing else, except `pdf_find.py` and PDF sources of `in_source.py`, which call `pdftotext` (poppler).

To adapt a skill to another team, change these places first:

- `meeting-minutes/references/team-profile.md` holds one team's conventions. Replace it.
- `research-report/scripts/prose_check.py --rules` takes your own unwanted characters, phrases and placeholders.
- The examples in `references/examples.md` are invented. Yours will teach more, if they may be shared.
- A skill is advice that gives way to your own rules. Where your team decides differently, say so in your instruction file.

### Check that the tool can see the descriptions

A skill is chosen by its description, and both tools may hide it.

- **Codex** lists skills by name only since version 0.176. To show descriptions again, set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart.
- **Claude Code** gives the whole list about 1 % of the context. When many skills are installed, those used least keep only their name. Switch off skills you do not use, or raise `skillListingBudgetFraction` in `~/.claude/settings.json`. `/context` shows the size of the list after trimming, and a start with `--debug` logs a warning when something was cut.

Naming the skill in the request works in either case. The descriptions of eighteen of them took about 3,000 tokens at the start of a session when measured.

## What has been checked

In short, with the detail in [docs/verification.md](docs/verification.md):

- **The scripts** each have a test file, and each was also run on real documents, tables, decks and session files against an independent computation or a hand reading. That found and repaired faults the invented tests had missed, among them a silent corruption and a wrong result printed with confidence. `python3 tools/check_repo.py` runs all tests and checks the form of every skill. The scripts check characters, not sense, and say so in their output.
- **Do the skills open when they should?** In short requests that named no skill, a fitting skill of this set opened in 27 of 28 sessions in one trial and in 11 of 12 on the newest skills. One skill failed to open on a real task that plainly called for it.
- **Do they improve the work?** Not shown beyond chance for most. On invented cases the model does nearly as well without a skill. On four real earlier tasks, one skill that had done harm no longer does and helps on one task, and one was revised with the answers in view. Three skills on long unattended work have not been tested on such work at all.
- **Not checked:** Codex beyond one session, models other than one, and the effect over weeks of real use.

Anyone can repeat the with-and-without comparison on the invented cases: `python3 tools/run_eval.py <skill>`.

## Where the ideas came from

The skills are written from the team's own experience. More than sixty ideas come from published skills, restated in our own words and listed with their source and the place they are used in [docs/sources.md](docs/sources.md).

The repository is under the MIT licence ([LICENSE](LICENSE)). Notices of adapted material are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## What stays out of this repository

Project data, results, names, file IDs, paths and quotes from conversations. Test cases here are invented.
