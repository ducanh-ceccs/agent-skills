# agent-skills

Twenty-two skills for doing research with an AI assistant and for the documents a research team writes every week. A skill is a folder with a text that the assistant reads when a task calls for it, here with small programs, templates and worked cases beside it. They work in Claude Code and Codex.

The texts hold the judgement one team built up by being corrected, such as when a comparison can carry a claim, what counts as a finding, how far to change a text that belongs to someone else. On short, clear questions a strong model does nearly as well alone; [what has been checked](#what-has-been-checked) says where they helped. Where a published skill or program already does a job well, ours call it at that step ([what comes from others](#what-comes-from-others)).

Each skill can be installed by itself, and the programs also run without an assistant. To try one before installing anything, give `uv run skills/research-slides/scripts/decks.py before.pptx after.pptx` two versions of a talk of yours.

![One of the pairs in the figure gallery: the same data drawn so that nothing shows, and drawn so that it does](skills/scientific-figures/assets/gallery/paired.png)

## The skills

Each name leads to the skill's own page, with an example, its parts, how far it was tested and how to adapt it.

| Skill | The problem it takes on | What comes with it |
|---|---|---|
| **Thinking about the research** | | |
| [`research-direction`](skills/research-direction/README.md) | A question grows out of the results one happens to have, or every option on the table is the safe one | a way to check earlier work, a positioning note, empty and filled in |
| [`study-design`](skills/study-design/README.md) | A comparison cannot carry the claim, a value is borrowed without asking what it stood for, a new measure hides its fault | a measure to try, written for Hypothesis, which finds the simplest case on which it goes the wrong way. A design note, empty and filled in |
| [`learn-from-literature`](skills/learn-from-literature/README.md) | A paper is cited, and nothing is learned from how it asked, designed and showed | `pdf_passage.py`: on which page a passage stands, and that page with the passage marked. Twenty lines that hold a table of studies against its papers |
| [`scientific-critique`](skills/scientific-critique/README.md) | A claim is accepted or attacked without checking, or one's own work is given up by reflex | 18 lines that put every series of a table side by side: what is the same, zero, flat, or never returns. Two briefs for an independent reviewer |
| [`findings-from-results`](skills/findings-from-results/README.md) | Many numbers and charts, no understanding. "No difference" written without evidence | a loop that tries a sentence under other cut-offs and places. One study carried from table to findings |
| **Models, results and what was done before** | | |
| [`check-a-model`](skills/check-a-model/README.md) | A model runs without error and does something other than what one thinks | four looks at saved tables in pandas. A small model that runs, with eight quiet faults and how each comes to light |
| [`trace-a-difference`](skills/trace-a-difference/README.md) | Two results that should agree do not, or nobody knows where a number came from | a join that takes two tables apart, checksums that say what a result was made from, thirteen short cases |
| [`build-on-past-work`](skills/build-on-past-work/README.md) | Work is done twice, or an old decision is silently reopened or silently obeyed | `said.py` prints what you wrote in past assistant sessions and shows where one stopped |
| [`keep-project-knowledge`](skills/keep-project-knowledge/README.md) | Notes pile up, contradict each other, and nobody can tell which one holds | the commands that find dead links, lost and closed notes. A small folder before and after |
| [`learn-from-feedback`](skills/learn-from-feedback/README.md) | A correction is applied to one line, or grows into a rule nobody follows | a card to check that a lesson was understood, and how to test a whole set |
| **Long work** | | |
| [`carry-work-through`](skills/carry-work-through/README.md) | Many parts that hang together, over hours or several sessions | one page that survives a crash or a context summary, a hook that shows it at the start of a session, `work_state.py` to hold it against the files |
| [`run-a-batch`](skills/run-a-batch/README.md) | A batch of long computations whose true state nobody can tell: finished, dead, stuck, or run twice | `batch.sh`, 137 lines that start, show, stop and restart it without running a job twice |
| **Showing and telling** | | |
| [`scientific-figures`](skills/scientific-figures/README.md) | A figure is drawn to look finished before anyone has looked at the data with it | a gallery of the same data drawn badly and well, `figure_check.py` for what the drawing hid |
| [`research-slides`](skills/research-slides/README.md) | Slides that are a report cut into pages | a sample deck as first draft and reworked, `decks.py`: the titles in order, or what changed between two versions |
| [`explain-clearly`](skills/explain-clearly/README.md) | An explanation that is correct and that the other person cannot use | three explanations written out in full, with the attempts that failed |
| [`stand-behind-your-work`](skills/stand-behind-your-work/README.md) | You present work others helped to make, and stall at "what exactly is in that number?" | a rehearsal written out, a run sheet with words against minutes |
| [`answer-people`](skills/answer-people/README.md) | A reply that answers the words and misses what the sender needs | one reply from the mail to the note for the sender |
| **Documents** | | |
| [`meeting-minutes`](skills/meeting-minutes/README.md) | Minutes nobody can act on, or an agenda that hides what needs talking | `transcript_gaps.py`: stretches of the recording that no note covers. One meeting from start to finish |
| [`daily-report`](skills/daily-report/README.md) | An update that reads like a diary | a few lines that lay out the day from sessions and commits. One day from raw sessions to the update |
| [`research-report`](skills/research-report/README.md) | A report that follows the order of the work and not the argument | do the numbers and quotations stand in the sources? One report before and after |
| [`research-manuscript`](skills/research-manuscript/README.md) | A draft only its authors can follow | the question that lets a fresh reader find where a paper contradicts itself. One short paper before and after |
| [`revise-existing-text`](skills/revise-existing-text/README.md) | A text with an owner comes back changed more than was asked | what a revision changed in fact, seven cases with a weak and a better way |

## How the parts fit

- `SKILL.md` is read by the assistant when the task calls for it. It holds judgement: what to ask, when, and why.
- `references/` are opened on one occasion, which a table at the top of `SKILL.md` names. `templates/` are filled in. `examples/` and `assets/` show one case whole.
- `scripts/` hold the few programs that nothing published replaced: ten in the whole repository. Each says in its first lines what it cannot tell, and has a test beside it. Where some lines of pandas or shell do the job, they stand in the text, and are tested as well.
- `evals/` are invented cases, each with a list of what a good answer does. Of the 63 requests 40 are in Vietnamese, the team's language; the lists are in English. `tools/run_eval.py` runs them with and without the skill, in sealed rooms, and has the products judged blind.

The skills do not depend on an instruction file of yours. If you keep one, let it hold what applies everywhere (what the assistant may do, how sure a claim has to be) and leave the how-to here, where it costs context only when it is used. [docs/design.md](docs/design.md) says how the skills are written and how to change them.

## What comes from others

The technical side is done well by others, and these skills call it at the step where it is needed. They hold the judgement around it: what to compare with what, whether a result is a finding, which view shows it, how far to change a text. None of the parts below is required. Where one is missing, the skill says what then remains undone.

| At this step | our skill | calls |
|---|---|---|
| tests, intervals, "no difference" | `findings-from-results` | `statistical-analysis` (K-Dense) |
| how many units, how to assign them, kinds of rival explanation | `study-design` | `statistical-power`, `experimental-design`, `hypothesis-generation` (K-Dense) |
| rare corners in which a new measure goes wrong | `study-design` | Hypothesis |
| units, uncertain values | `check-a-model`, `study-design` | `uncertainty-and-units` (K-Dense) |
| rules for the input tables of a model | `check-a-model` | pandera |
| rival forecasts, scores for distributions, a stored table as reference, a search for the input on which two versions part | `check-a-model` | statsforecast, scoringrules, pytest-regressions, Hypothesis |
| finding papers, one paper closely, a systematic review | `learn-from-literature`, `research-direction` | `paper-lookup`, `literature-review` (K-Dense), `nature-paper-xray` ([nature-skills](https://github.com/Yuan1z0825/nature-skills)) |
| drawing, colours, export | `scientific-figures` | `dataviz` (in Claude Code), `nature-figure`, `scientific-visualization` (K-Dense) |
| colours some readers cannot tell apart, chart form | `figure_check.py` calls it | [figure-gate](https://github.com/narenp12/figure-gate) |
| the .pptx file | `research-slides` | `pptx` (Anthropic) |
| a talk in LaTeX Beamer; the defence of a thesis | `research-slides`, `stand-behind-your-work` | [`econ-slides`](https://github.com/hanlulong/econ-slides-skill), [`thesis-viva`](https://github.com/NoNightWatch/EZ-PhD-Mock-Viva) |
| main text or supplement, the discussion, what goes with a submission, references | `research-manuscript` | `nature-shared`, `nature-writing`, `citation-management` (K-Dense) |
| the report of a referee | `scientific-critique` | `peer-review` (K-Dense) |
| many uncertain inputs | `study-design` | [SALib](https://github.com/SALib/SALib) |
| replies to reviewers | `answer-people`, `revise-existing-text` | `nature-response` |
| tracked changes; what an edit broke elsewhere | `revise-existing-text` | `docx` (Anthropic), a program of [academic-writing-skills](https://github.com/WenyuChiou/academic-writing-skills), `latexdiff`, `latexpand` |
| sounding less like a machine | `research-report` | [`humanizer`](https://github.com/blader/humanizer) |
| large tables; chains that are rerun; what a result was made from; which files were read | `trace-a-difference` | datacompy, Snakemake or DVC, `sha256sum`, `strace` |
| no double run, handing out jobs, one queue, memory of a job | `run-a-batch` | `flock`, GNU parallel, pueue, con-duct |
| links and doubled passages in many notes | `keep-project-knowledge` | lychee, jscpd |
| the statement on data in a paper, the archive for it | `trace-a-difference`, `research-manuscript` | `nature-data` |
| fetching data so that a change at the source is noticed; files without a licence; describing a table | `trace-a-difference` | pooch, DVC or DataLad, `reuse`, frictionless |
| one file of numbers for a report and its slides | `revise-existing-text` | Quarto, pandoc |
| the sources of a report as text; faults in Markdown | `research-report` | markitdown, markdownlint-cli2, lychee |
| finding and marking a passage in a PDF | `learn-from-literature` | PyMuPDF |
| what a revision changed | `revise-existing-text` | `git diff --word-diff` |

`companions.json` says at which commit each was looked at and what to mind.

The K-Dense skills tell the assistant to add the publisher's own paper to your references. Cite it only if you want to.

For five skills there are close alternatives, worth a look if they fit your work better: `light-design` and `light-analysis` from [Light-Science](https://github.com/Light0305/Light-Science) (in Chinese, built around a project folder with fixed files, and the stronger base for experiments with subjects or machine-learning benchmarks) for `study-design` and `findings-from-results`; `nature-writing` from nature-skills for `research-manuscript`; [Karthik's collection](https://github.com/skthewimp/karthik-data-visualization-skill) and [viz](https://github.com/SNL-UCSB/data-visualization-skill) for `scientific-figures`; [academic-pptx](https://github.com/Gabberflast/academic-pptx-skill) for `research-slides`.

## Install, update, adapt

**Claude Code and Codex together,** with the installer [`skills`](https://github.com/vercel-labs/skills). It keeps one copy in `~/.agents/skills`, which both read, and updates it:

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -g -a claude-code -a codex             # pick from a list, or name them: -s study-design -s research-report
npx skills@1.12.2 add K-Dense-AI/scientific-agent-skills#e4e38c16181e688f379e7fbe287a9fae882b447d -g -a claude-code -a codex \
    -s statistical-analysis -s statistical-power -s experimental-design -s hypothesis-generation -s uncertainty-and-units -s paper-lookup \
    -s literature-review -s citation-management -s peer-review -s scientific-visualization
npx skills@1.12.2 add Yuan1z0825/nature-skills#ac2fb6a7c7c537ce9e06688393b1fe8b2e3b00ca -g -a claude-code -a codex \
    -s nature-figure -s nature-paper-xray -s nature-response -s nature-shared -s nature-writing -s nature-data
npx skills@1.12.2 remove study-design -g                                                # one skill; nothing else is touched
```

**The version we checked and the newest one are two things.** The commands above, the plugins and the calls in our texts (`npx jscpd@5.4.4`) name the version that was read or run; `companions.json` lists them with the date. A skill put in at a commit stays there. `npx skills@1.12.2 update -g` fetches the newest of those put in without one, and nobody here has read that. `python3 tools/what_is_installed.py` shows where your machine differs from the list, `--online` also where a publisher has moved on. To take a newer version: read what changed, try it, then change the number in `companions.json`, the marketplace file and the text; `tools/check_repo.py` refuses when the three disagree. A weekly run of the tests on GitHub uses the newest libraries, so that a break shows there and not in a session.

**Claude Code alone, everything in one step,** ours and the companions at the commits we looked at:

```bash
claude plugin install research-everything --marketplace ducanh-ceccs/agent-skills
```

The parts can be had one by one: `research-thinking`, `long-work`, `research-documents`, `companions-k-dense`, `companions-nature`. A skill is then called `research-thinking:study-design`. The part `long-work` also adds a hook: one line to each session that says when to open `carry-work-through`, and the state pages of the folder when there are any. In Codex: `codex plugin marketplace add ducanh-ceccs/agent-skills && codex plugin add research-thinking@research-work-skills`.

**To work on the skills,** clone the repository and link the folders:

```bash
for n in $(ls skills); do for d in ~/.claude/skills ~/.codex/skills; do mkdir -p "$d"; ln -sfn "$PWD/skills/$n" "$d/$n"; done; done
```

Use one of the three ways, or every skill is listed twice.

To use one skill only, link or copy that folder; every script and example it needs is inside. `python3 tools/check_repo.py` proves this by copying each folder alone into an empty directory and running its tests there.

The scripts need Python 3.9 or later. `pdf_passage.py` needs PyMuPDF and `decks.py` python-pptx, which `uv run` fetches by itself; `figure_check.py` needs matplotlib. The lines of code in the texts mostly use pandas. Each skill says what is missing when an outside program is not there.

To adapt a skill to another team, change these places first:

- `meeting-minutes/references/team-profile.md` and `research-slides/references/team-profile.md` hold one team's conventions. Replace them.
- The examples in `references/examples.md` are invented. Yours will teach more, if they may be shared.
- A skill is advice that gives way to your own rules. Where your team decides differently, say so in your instruction file.

### Check that the tool can see the descriptions

A skill is chosen by its description, and both tools may hide it.

- **Codex** lists skills by name only since version 0.176. To show descriptions again, set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart. `codex debug prompt-input x` prints what the model gets to see, without calling it. The Codex manual now names `~/.agents/skills` as the folder for skills; version 0.180 reads both.
- **Claude Code** gives the whole list about 1 % of the context. When many skills are installed, those used least keep only their name. Switch off skills you do not use, or raise `skillListingBudgetFraction` in `~/.claude/settings.json`. `/context` shows the size of the list after trimming, and a start with `--debug` logs a warning when something was cut.

Naming the skill in the request works in either case. How much of each description survives depends on how many skills are installed; in Codex, `max_context_tokens = 10000` under `[skills]` in `config.toml` makes room for more.

## What has been checked

In short, with the numbers in [docs/verification.md](docs/verification.md) and in each skill's README:

- **The scripts.** On 28 December 2026 every one of 28 was run beside outside programs and beside a few lines of pandas, shell or PyMuPDF on the same input, and its real use was counted: 7 had been called at all in four days, 21 never. For 17 of them an outside tool or a few lines in the text do the same, eight became four small programs, one was cut to the half that nobody else has, and two stayed. What replaced each, and what was lost, stands in [docs/verification.md](docs/verification.md).
- **Do the skills open when they should?** In 19 of 21 short everyday requests that named no skill, the fitting one opened, with some sixty other skills installed. The other two were questions the assistant answered at once. The exception is `carry-work-through`: a long job did not open it in 9 of 9 tries, until one line in the instruction file named it (then 6 of 6). The line is in [docs/verification.md](docs/verification.md).
- **Do they improve the work?** On single, clear requests, not measurably. In a trial with four arms (nothing, 28 published skills, ours, both) on three tasks all came out level, and one of our texts made figures too full; it has been changed. Where a difference showed, it was in long work over several sessions, where wishes said once were kept, and there a published skill did as well. What ours add is the judgement one team wants applied.
- **Do they get along with the skills of others?** With 22 of ours and 16 of others on offer, a skill made for the whole request opened in 10 of 10 sessions, whether ours were there or not, and ours stayed closed beside it. For a step inside a larger job ours call the other one.
- **Can these numbers be trusted?** Only so far. Two runs of one set-up differ by more than most of the gains, and an AI judge agreed with the person's own choice in 9 of 14 pairs. The page says what follows from that.
- **Do they capture the experience they came from?** The words were checked against the records, cases against the lessons were searched for, and the person ruled on the main ones. A blind test says that they do not make an assistant foresee that person's reactions. See [learn-from-feedback](skills/learn-from-feedback/README.md).

## Where the ideas came from

The skills are written from the team's own experience. Ideas from published skills, papers and guides are restated in our own words and listed with their source and the place they are used in [docs/sources.md](docs/sources.md).

The repository is under the MIT licence ([LICENSE](LICENSE)). Notices of adapted material are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## What stays out of this repository

Project data, results, names, file IDs, paths and quotes from conversations. Test cases here are invented.
