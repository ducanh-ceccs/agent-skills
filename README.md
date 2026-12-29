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
| [`learn-from-literature`](skills/learn-from-literature/README.md) | A paper is cited, and nothing is learned from how it asked, designed and showed | `pdf_passage.py`: on which page a passage stands, and that page with the passage marked. `check_against.py`: do the numbers and quotations of many notes stand on the pages they name |
| [`scientific-critique`](skills/scientific-critique/README.md) | A claim is accepted or attacked without checking, or one's own work is given up by reflex | two briefs for an independent reviewer. Four invented reports to try your eye on, one of them without a fault |
| [`findings-from-results`](skills/findings-from-results/README.md) | Many numbers and charts, no understanding. "No difference" written without evidence | a loop that tries a sentence under other cut-offs and places. One study carried from table to findings |
| **Models, results and what was done before** | | |
| [`check-a-model`](skills/check-a-model/README.md) | A model runs without error and does something other than what one thinks | four looks at saved tables in pandas. A small model that runs, with eight quiet faults and how each comes to light |
| [`trace-a-difference`](skills/trace-a-difference/README.md) | Two results that should agree do not, or nobody knows where a number came from | a join that takes two tables apart, checksums that say what a result was made from, thirteen short cases |
| [`build-on-past-work`](skills/build-on-past-work/README.md) | Work is done twice, or an old decision is silently reopened or silently obeyed | `said.py` prints what you wrote in past assistant sessions and shows where one stopped |
| [`keep-project-knowledge`](skills/keep-project-knowledge/README.md) | Notes pile up, contradict each other, and nobody can tell which one holds | `same_cell.py`: one quantity with two values across many notes. The commands that find dead links and lost notes. A small folder before and after |
| [`learn-from-feedback`](skills/learn-from-feedback/README.md) | A correction is applied to one line, or grows into a rule nobody follows | a card to check that a lesson was understood, and how to test a whole set |
| **Long work** | | |
| [`carry-work-through`](skills/carry-work-through/README.md) | Many parts that hang together, over hours or several sessions | one page that survives a crash or a context summary, a hook that shows it at the start of a session, `work_state.py` to hold it against the files |
| [`run-a-batch`](skills/run-a-batch/README.md) | A batch of long computations whose true state nobody can tell: finished, dead, stuck, or run twice | `batch.sh`, one file that starts, shows, stops and restarts it without running a job twice |
| **Showing and telling** | | |
| [`scientific-figures`](skills/scientific-figures/README.md) | A figure is drawn to look finished before anyone has looked at the data with it | a gallery of the same data drawn badly and well, `figure_check.py` for what the drawing hid |
| [`research-slides`](skills/research-slides/README.md) | Slides that are a report cut into pages | a sample deck as first draft and reworked, `decks.py`: the titles in order, or what changed between two versions |
| [`explain-clearly`](skills/explain-clearly/README.md) | An explanation that is correct and that the other person cannot use | three explanations written out in full, with the attempts that failed |
| [`stand-behind-your-work`](skills/stand-behind-your-work/README.md) | You present work others helped to make, and stall at "what exactly is in that number?" | a rehearsal written out, a run sheet with words against minutes |
| [`answer-people`](skills/answer-people/README.md) | A reply that answers the words and misses what the sender needs | one reply from the mail to the note for the sender |
| **Documents** | | |
| [`meeting-minutes`](skills/meeting-minutes/README.md) | Minutes nobody can act on, or an agenda that hides what needs talking | `transcript_gaps.py`: stretches of the recording that no note covers. One meeting from start to finish |
| [`daily-report`](skills/daily-report/README.md) | An update that reads like a diary | a few lines that lay out the day from sessions and commits. One day from raw sessions to the update |
| [`research-report`](skills/research-report/README.md) | A report that follows the order of the work and not the argument | how to argue for a change and compare two versions. One report before and after |
| [`research-manuscript`](skills/research-manuscript/README.md) | A draft only its authors can follow | the question that lets a fresh reader find where a paper contradicts itself. One short paper before and after |
| [`revise-existing-text`](skills/revise-existing-text/README.md) | A text with an owner comes back changed more than was asked | what a revision changed in fact, one content in several versions, eight cases with a weak and a better way |

## How the parts fit

- `SKILL.md` is read by the assistant when the task calls for it. It holds judgement: what to ask, when, and why.
- `references/` are opened on one occasion, which a table at the top of `SKILL.md` names. `templates/` are filled in. `examples/` and `assets/` show one case whole.
- `scripts/` hold the few programs that nothing published replaced: ten in the whole repository. Each says in its first lines what it cannot tell, and has a test beside it. Where some lines of pandas or shell do the job, they stand in the text, and are tested as well.
- `evals/` are invented cases, each with a list of what a good answer does. Of the 63 requests 40 are in Vietnamese, the team's language; the lists are in English. `tools/run_eval.py` runs them with and without the skill, in sealed rooms, and has the products judged blind.

The skills do not depend on an instruction file of yours. If you keep one, let it hold what applies everywhere (what the assistant may do, how sure a claim has to be) and leave the how-to here, where it costs context only when it is used. [docs/design.md](docs/design.md) says how the skills are written and how to change them.

## What comes from others

The technical side is done well by others, and these skills call it at the step where it is needed: tests and sample sizes, finding papers, drawing, replies to reviewers, Word and PowerPoint files, the check of references, handing out jobs. Ours hold the judgement around it: what to compare with what, whether a result is a finding, which view shows it, how far to change a text.

**None of it is required.** Eight skills of others come up often and are installed by the commands below. Eleven more are for one occasion each. Programs are fetched for one run by the command that needs them, or named with the line that installs them. [docs/companions.md](docs/companions.md) says for each one which skill calls it, for what, what to mind, what happens without it, and at which version it was read or run.

For five skills there are close alternatives, worth a look if they fit your work better: `light-design` and `light-analysis` from [Light-Science](https://github.com/Light0305/Light-Science) (in Chinese, built around a project folder with fixed files, and the stronger base for experiments with subjects or machine-learning benchmarks) for `study-design` and `findings-from-results`; `nature-writing` from [nature-skills](https://github.com/Yuan1z0825/nature-skills) for `research-manuscript`; [Karthik's collection](https://github.com/skthewimp/karthik-data-visualization-skill) and [viz](https://github.com/SNL-UCSB/data-visualization-skill) for `scientific-figures`; [academic-pptx](https://github.com/Gabberflast/academic-pptx-skill) for `research-slides`.

## Install

There are two ways. **Use one of them,** or every skill is listed twice.

### With the installer `skills`: Claude Code, Codex and others

It needs Node.js, keeps one copy in `~/.agents/skills`, and links it into each tool. Leave out `-g` to install for the project you are in.

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills                                                  # shows the three groups; pick skills and tools from the list
npx skills@1.12.2 add ducanh-ceccs/agent-skills -g -a claude-code -a codex -s study-design       # one skill
npx skills@1.12.2 add ducanh-ceccs/agent-skills -g -a claude-code -a codex -s '*'                # all of them

# one group
npx skills@1.12.2 add ducanh-ceccs/agent-skills -g -a claude-code -a codex \
    -s research-direction -s study-design -s learn-from-literature -s scientific-critique -s findings-from-results -s check-a-model -s trace-a-difference
npx skills@1.12.2 add ducanh-ceccs/agent-skills -g -a claude-code -a codex \
    -s carry-work-through -s run-a-batch -s build-on-past-work -s keep-project-knowledge -s learn-from-feedback
npx skills@1.12.2 add ducanh-ceccs/agent-skills -g -a claude-code -a codex \
    -s scientific-figures -s research-slides -s explain-clearly -s answer-people -s stand-behind-your-work -s meeting-minutes -s daily-report \
    -s research-report -s research-manuscript -s revise-existing-text
```

The eight skills of others that ours call most often:

```bash
npx skills@1.12.2 add K-Dense-AI/scientific-agent-skills#e4e38c16181e688f379e7fbe287a9fae882b447d -g -a claude-code -a codex \
    -s statistical-analysis -s statistical-power -s experimental-design -s paper-lookup
npx skills@1.12.2 add Yuan1z0825/nature-skills#ac2fb6a7c7c537ce9e06688393b1fe8b2e3b00ca -g -a claude-code -a codex \
    -s nature-figure -s nature-paper-xray -s nature-response -s nature-shared
```

The installer shows what security scanners say about each and stops at the rating "critical" until you confirm. On 29 December 2026 `paper-lookup` had it, and then **nothing of that command is installed.** [Why, and what we saw](docs/companions.md#what-the-installer-says-about-them). If you accept it, add `-y`; otherwise leave `-s paper-lookup` out. When it cannot fetch the ratings (too many requests in an hour, or telemetry switched off), it installs without stopping, so a run without a warning is no clean bill.

### As plugins: Claude Code or Codex, no Node.js

```bash
claude plugin install research-everything --marketplace ducanh-ceccs/agent-skills                # the three groups and the eight skills of others
claude plugin install research-thinking --marketplace ducanh-ceccs/agent-skills                  # or parts: long-work, research-documents, companions-k-dense, companions-nature

codex plugin marketplace add ducanh-ceccs/agent-skills
codex plugin add research-thinking@research-work-skills                                          # part by part. `research-everything` brings nothing here: Codex does not follow dependencies
```

A skill is then called `research-thinking:study-design`. In Claude Code the part `long-work` also adds a hook: one line to each session that says when to open `carry-work-through`, and the state pages of the folder when there are any.

### See, update, change the version, remove

| | installer | Claude Code plugin | Codex plugin |
|---|---|---|---|
| Is it there? | `npx skills@1.12.2 ls -g`, also for skills that were copied or linked by hand | `claude plugin list` | `codex plugin list` |
| Is there a newer one? | `npx skills@1.12.2 check -g`, only for what was installed without a commit | the update says so | |
| Update | `npx skills@1.12.2 update -g` | `claude plugin marketplace update research-work-skills`, then `claude plugin update research-thinking@research-work-skills`, once for each part you have; `research-everything` does not bring the others along | `codex plugin marketplace upgrade`, then `codex plugin add` again for each part |
| A certain version | `add ducanh-ceccs/agent-skills#v1.1.0 ...` | `claude plugin marketplace remove research-work-skills` when you have it already, which removes its plugins too; then `claude plugin marketplace add ducanh-ceccs/agent-skills#v1.1.0`, then install | `codex plugin marketplace remove research-work-skills`, then `codex plugin marketplace add ducanh-ceccs/agent-skills --ref v1.1.0`, then add |
| Remove | `npx skills@1.12.2 remove study-design -g` | `claude plugin uninstall research-everything@research-work-skills --prune -y` | `codex plugin remove research-thinking@research-work-skills` |

A version is a tag of this repository or a commit in its full 40 characters. What was installed at a commit stays there: `update` moves only what was installed without one, and nobody here has read what it then brings. So the commands for skills of others name a commit, and those for ours do not.

### When something is in the way

- **You have one of the skills already,** from its publisher or changed by you. Keep yours and leave its `-s` out. Ours call it by its name, and any version will do. With `-y`, **and always when an assistant runs the command,** the installer overwrites what is there without asking, your changes included. So copy a changed skill away first, also before `-s '*'`.
- **You have another tool for the same job.** Keep it. A text here says "the skill X, if you have it" and what is wanted from it, so the assistant can ask the one you have.
- **A name in the list is wrong or has been renamed.** The installer passes over it without an error, so look at the list it prints.
- **A repository or commit is gone.** The installer says so and installs nothing. Ours work without; tell us in an issue.
- **No Node.js:** plugins, or copy a folder from `skills/` into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). **No uv:** a script that needs a library says which one to install with `pip`. **No Python:** the texts work, the scripts do not.

To use one skill only, everything it needs is inside its folder; `python3 tools/check_repo.py` proves this by copying each folder alone into an empty directory and running its tests there. The scripts need Python 3.9 or later.

To work on the skills, clone the repository and link the folders:

```bash
for n in $(ls skills); do for d in ~/.claude/skills ~/.agents/skills; do mkdir -p "$d"; ln -sfn "$PWD/skills/$n" "$d/$n"; done; done
```

To adapt a skill to another team, change these places first:

- `meeting-minutes/references/team-profile.md` and `research-slides/references/team-profile.md` hold one team's conventions. Replace them.
- The examples in `references/examples.md` are invented. Yours will teach more, if they may be shared.
- A skill is advice that gives way to your own rules. Where your team decides differently, say so in your instruction file.

### Check that the tool can see the descriptions

A skill is chosen by its description, and both tools may hide it.

- **Codex** lists skills by name only since version 0.176. To show descriptions again, set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart. `codex debug prompt-input x` prints what the model gets to see, without calling it. The Codex manual now names `~/.agents/skills` as the folder for skills; version 0.180 reads both.
- **Claude Code** gives the whole list about 1 % of the context, 2,000 tokens of 200,000. When many skills are installed, those used least keep only their name. Our 22 take about 1,800 tokens and the eight of others 1,200, so all together are too many for that size. Install the group you work with, switch off skills you do not use, or set `"skillListingBudgetFraction": 0.02` in `~/.claude/settings.json`. `/context` shows the size of the list after trimming, and a start with `--debug` logs a warning when something was cut.

Naming the skill in the request works in either case. How much of each description survives depends on how many skills are installed; in Codex, `max_context_tokens = 10000` under `[skills]` in `config.toml` makes room for more.

## What has been checked

In short, with the numbers in [docs/verification.md](docs/verification.md) and in each skill's README:

- **Do they improve the work?** On single, clear requests, not measurably: a strong model does those alone, and sessions with our skills cost about twice as much. What showed was in long work over several sessions, where wishes said once were kept (a published skill did as well), and in steps that nobody asks for and that are then left out, such as holding a forecast against a simple rule (a large model 8 of 8 answers with, 1 of 8 without; a small one 5 of 6 and 4 of 6). What ours add is the judgement one team wants applied.
- **Did they ever do harm?** Yes. Replies that got longer than asked and figures with too much in them are repaired. A small model that should only reword a report adds reasons to it, less than before the text was changed and still more than without the skill; for that request use `humanizer`.
- **Do they open when they should?** In 19 of 21 short everyday requests that named no skill. `carry-work-through` does not on long jobs, until one line in your instruction file names it. Naming the skill always works.
- **Do they get along with the skills of others?** A skill made for the whole request opens by itself, and ours stay closed beside it. For a step inside a larger job ours name the other one. A strong model often does that step by itself all the same.
- **Are the texts right?** Three outside readings on 29 December 2026 found 62 places that were wrong, too wide or in the wrong spot, some of them in the worked examples. They are corrected. Expect more of the kind, and tell us.
- **Can a stranger install them?** Fresh sessions with nothing but this page did, for three different needs.
- **Can these numbers be trusted?** Only so far. Two runs of one set-up differ by more than most of the gains, and an AI judge agreed with the person's own choice in 9 of 14 pairs.

## Where the ideas came from

The skills are written from the team's own experience. Ideas from published skills, papers and guides are restated in our own words and listed with their source and the place they are used in [docs/sources.md](docs/sources.md).

The repository is under the MIT licence ([LICENSE](LICENSE)). Notices of adapted material are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## What stays out of this repository

Project data, results, names, file IDs, paths and quotes from conversations. Test cases here are invented.
