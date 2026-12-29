# What our skills use from others

**None of this is required.** Every skill of ours works alone. Where a program is missing, the text says what to do instead. Where a skill is missing, the assistant does the step itself, and the two cases in which a reader would take it for granted that a check was made say so (references, "no difference").

- **Often**: the step comes up in most work of that kind. Eight skills. They are in the plugins `companions-k-dense` and `companions-nature` and in the two commands on the [front page](../README.md#install).
- **On occasion**: only for the case named, so install it when the case is there. Every skill that lies ready costs some of the room in which the assistant sees the list.

`skills-lock.json` in this repository names the commit and the checksum at which each skill was read. The installer [`skills`](https://github.com/vercel-labs/skills) wrote it and reads it; nobody types into it. To take a newer version of one: read what changed, try it, install it at the new commit in a folder that holds this lock file, and let `tools/check_repo.py` name every other place that still has the old one.

## Skills

| Skill | From | Called by | When | For what, and what to mind | Without it |
|---|---|---|---|---|---|
| `statistical-analysis` | K-Dense-AI/scientific-agent-skills, MIT | `findings-from-results` | often | the interval or test behind a sentence, an equivalence test before "no difference". Leave its order of work, which is made for one planned test | the assistant computes the interval and says how, or does not write "no difference" |
| `statistical-power` | K-Dense-AI/scientific-agent-skills, MIT | `study-design` | often | how many units it takes to find a difference. Not for the width of an estimate or for "no worse" | the design is simulated |
| `experimental-design` | K-Dense-AI/scientific-agent-skills, MIT | `study-design` | often | who gets what, in which groups, and the layout of runs | the page describes it |
| `paper-lookup` | K-Dense-AI/scientific-agent-skills, MIT | `learn-from-literature`, `research-direction` | often | searches in eighteen databases, and which of them fail without an error. May ask for an address or a key, or look for one in a `.env` file | the search of the assistant, and the reply says how far it went |
| `nature-figure` | Yuan1z0825/nature-skills, Apache-2.0 | `scientific-figures` | often | drawing for a journal in Python or R, text that collides in a PDF. Can send a drawing to a service when asked for an AI picture | the drawing library, and looking at the page |
| `nature-paper-xray` | Yuan1z0825/nature-skills, Apache-2.0 | `learn-from-literature` | often | one paper read closely. Say that you want answers, or it writes a long text | our questions |
| `nature-response` | Yuan1z0825/nature-skills, Apache-2.0 | `answer-people`, `revise-existing-text` | often | the whole reply to reviewers. For a few comments leave out its tracker and statuses | one reply at a time |
| `nature-shared` | Yuan1z0825/nature-skills, Apache-2.0 | `research-manuscript` | often | no skill to start: files that the other nature skills read, and two that ours read | the journal's own page |
| `peer-review` | K-Dense-AI/scientific-agent-skills, MIT | `scientific-critique` | on occasion | the report of a referee, with the reporting guideline of the field; asks first whether the journal allows AI | the judgement without the form |
| `literature-review` | K-Dense-AI/scientific-agent-skills, MIT | `learn-from-literature` | on occasion | a systematic review with its stages. Can send text to a picture service | the PRISMA page |
| `uncertainty-and-units` | K-Dense-AI/scientific-agent-skills, MIT | `check-a-model`, `study-design` | on occasion | converting units, values that carry an error budget. Its list of plausible sizes is about cells and fluids | by hand |
| `nature-writing` | Yuan1z0825/nature-skills, Apache-2.0 | `research-manuscript` | on occasion | one file of it: cover letter, highlights, declarations | the journal's guide |
| `nature-data` | Yuan1z0825/nature-skills, Apache-2.0 | `trace-a-difference`, `research-manuscript` | on occasion | the statement on data, the choice of an archive | the statement by hand |
| `docx` | anthropics/skills, Apache-2.0 | `revise-existing-text` | on occasion | real tracked changes in a Word file. Needs `lxml` and `defusedxml` for Python, and `docx` from npm for new files | a table of changes |
| `pptx` | anthropics/skills, Apache-2.0 | `research-slides` | on occasion | making and changing the .pptx file. Wants a picture on every slide; our page wins there | the storyline as text |
| `humanizer` | blader/humanizer, MIT | `research-report` | on occasion | a last pass over an English text. Its own text allows it to add facts and to reorder: forbid both | rereading |
| `viet-nhu-nguoi` | anhnx000/viet-nhu-nguoi, MIT | `research-report` | on occasion | the same for Vietnamese; keeps facts by its own rule, and `check_facts.py old new` finds a lost number, "không" or "có thể". May offer to save a voice in your instruction file | rereading |
| `econ-slides` | hanlulong/econ-slides-skill, MIT | `research-slides` | on occasion | a talk in LaTeX Beamer; needs TeX and PyMuPDF | `git diff` and `grep` on the source |
| `thesis-viva` | NoNightWatch/EZ-PhD-Mock-Viva, MIT | `stand-behind-your-work` | on occasion | questions for the defence of a thesis. Read, not run | our rehearsal |

One command for each occasion (`-g` for all your projects; leave it out for the project you are in):

```bash
npx skills@1.12.2 add K-Dense-AI/scientific-agent-skills#e4e38c16181e688f379e7fbe287a9fae882b447d -g -a claude-code -a codex -s peer-review
npx skills@1.12.2 add K-Dense-AI/scientific-agent-skills#e4e38c16181e688f379e7fbe287a9fae882b447d -g -a claude-code -a codex -s literature-review
npx skills@1.12.2 add K-Dense-AI/scientific-agent-skills#e4e38c16181e688f379e7fbe287a9fae882b447d -g -a claude-code -a codex -s uncertainty-and-units
npx skills@1.12.2 add Yuan1z0825/nature-skills#ac2fb6a7c7c537ce9e06688393b1fe8b2e3b00ca -g -a claude-code -a codex -s nature-writing -s nature-data   # before a submission
npx skills@1.12.2 add anthropics/skills#719bc4d770751e89b8937629f83a2f87bcdef070 -g -a claude-code -a codex -s docx -s pptx                           # Word and PowerPoint files
npx skills@1.12.2 add blader/humanizer#772ddef05eaca885ea74a24eb3ff56c96a200a3b -g -a claude-code -a codex
npx skills@1.12.2 add anhnx000/viet-nhu-nguoi#4d543f4652fdcf75fb46d12742aba2b596b9574e -g -a claude-code -a codex
npx skills@1.12.2 add hanlulong/econ-slides-skill#d7ca46962205951e0801802cd8a322439a6f580c -g -a claude-code -a codex
npx skills@1.12.2 add NoNightWatch/EZ-PhD-Mock-Viva#ed4e3d962ba7d9bc3d97f8e8d05cd73085dce4f8 -g -a claude-code -a codex
```

**All of them for one project,** at exactly these versions, so that everybody who works in it has the same: copy `skills-lock.json` into the folder of the project (if it has none of its own yet) and run `npx skills@1.12.2 install`. `npx skills@1.12.2 check` then names those that are missing or were changed here. It does not say that a publisher has gone on, because all are installed at a commit; `git ls-remote https://github.com/blader/humanizer HEAD` shows the newest one there.

### What the installer says about them

Before it installs, `skills` shows what three scanners of the site skills.sh found, and it stops at the rating "critical" until you confirm. A session that runs the command for you is stopped there too, **and then nothing of the whole command is installed.** When the ratings cannot be fetched (too many requests in an hour, or telemetry switched off), it installs without stopping. On 29 December 2026 this concerned:

| Skill | Rated critical because | What we saw at the commit named above |
|---|---|---|
| `paper-lookup` | it asks to add the publisher's paper to your references, and may read four named keys from a `.env` file | both are there. Refuse both |
| `peer-review` | an address of a guideline site in a table of sources | a table with 41 addresses of publishers and guidelines, no program that calls them |
| `docx`, `pptx` | a helper for LibreOffice compiled in `/tmp` and loaded into it | it is there, and does what its text says |
| `humanizer` | it may add facts that you did not give | it is there, see above |

The ratings change from week to week, and a rating is no reading. Look at the skill, then add `-y` to the command, or leave it out of the list.

### Dropped on 29 December 2026

`citation-management`: its checker fetches title, authors and year of a reference and never compares them, so of four planted faults it named one. `bibtex-check` named all four. `hypothesis-generation`: we used nine words of it, and they stand in `study-design` now. `scientific-visualization`: the third skill for one step, and nothing of ours used a part of it.

## Programs

"Fetched" means that the command in the skill brings the program for one run and leaves nothing installed; it needs [uv](https://docs.astral.sh/uv/) or Node.js, and the network. What is not there is named in the skill together with a way to go on. Programs that most systems have or that a project chooses for itself (`git`, `flock`, `strace`, `pandoc`, LaTeX tools, Snakemake, DataLad) are named in the texts without a version.

| Program | Version | Called by | For what | How it comes | Licence; how it was tried |
|---|---|---|---|---|---|
| figure-gate | 0.10.0 | `scientific-figures` | colour-blind safety, contrast, chart form; called by `figure_check.py` | `pip install figure-gate==0.10.0` | MIT; ran on 250 figures |
| bibtex-updater | 1.12.0 | `research-manuscript` | holds title, authors, year and DOI of each reference against Crossref and others (its command is `bibtex-check`) | fetched by `uvx`, the full command stands in the skill | MIT; of five references with four planted faults it named the four, of seven with four it missed an author too many. Sends the entries to public indexes; ends with status 5 when one of them did not answer, and can then take minutes |
| bibtexparser | 1.4.3 | `research-manuscript` | bibtex-updater 1.12.0 does not start with version 2 of it | fetched with it | MIT; see above |
| academic-writing-skills | 1878310b5fa51afabdcd1757154852a4f3e8b8cd | `revise-existing-text` | one program of it, `audit_revision_coherence.py`: sentences nobody touched that an edit made wrong | `git clone` of WenyuChiou/academic-writing-skills at this commit | MIT; ran on invented and on published revisions. On one invented pair the stale number stood only in its list to reread |
| SALib | 1.6.0 | `study-design` | screening and variance shares for many uncertain inputs | `pip install SALib==1.6.0` | MIT; ran on the example |
| hypothesis | 6.179.0 | `study-design`, `check-a-model` | rare corners in which a new measure goes wrong | fetched by the command, `uvx --with hypothesis==6.179.0 pytest@9.2.0` | MPL-2.0; found two rare faults in ten of ten tries; the template is written for it |
| pandera | 0.37.1 | `check-a-model` | rules for input tables of a Python model | `pip install pandera==0.37.1` | MIT; ran on the example |
| datacompy | 1.3.0 | `trace-a-difference` | large tables, parquet, tolerances | fetched, `uvx datacompy@1.3.0`; 457 MB with what it brings | Apache-2.0; ran on ten pairs of tables |
| con-duct | 0.23.0 | `run-a-batch` | memory of a job with several processes | fetched, `uvx con-duct@0.23.0` | MIT; ran on one job |
| lychee | 0.25.0 | `keep-project-knowledge` | links to files and headings in notes | one file from its releases on GitHub | Apache-2.0; ran on 2,246 notes in 3 seconds |
| pymupdf | 2.3 | `learn-from-literature` | words of a PDF with their places, page pictures; used by `pdf_passage.py` and `check_against.py` | fetched by `uv run`, or `pip install pymupdf` | AGPL-3.0; 160 of 160 sentences of four papers, 135 of 137 pieces of 12 library PDFs |
| python-pptx | 1.0.2 | `research-slides` | reading decks; used by `decks.py` | fetched by `uv run`, or `pip install python-pptx` | MIT; ran on two versions of a deck of 173 slides |
| markitdown | 0.1.10 | `research-report`, `research-manuscript`, `revise-existing-text` | Word, Excel, PowerPoint and PDF as plain text | fetched, `uvx 'markitdown[all]==0.1.10'` | MIT; ran on PDFs, decks and Word files |
| jscpd | 5.4.4 | `keep-project-knowledge` | passages that stand in two notes | fetched, `npx jscpd@5.4.4` | MIT; ran on 2,375 notes in 33 seconds |
| pueue | 4.0.5 | `run-a-batch` | one queue for several batches and sessions | two files from its releases on GitHub | Apache-2.0; ran and was killed in the middle; needs the lock of batch.sh inside each job |
| GNU parallel | 20261122 | `run-a-batch` | hands out jobs, also over ssh, by memory and load | the system's package manager, or conda-forge | GPL-3.0; ran and was killed in the middle; needs the lock of batch.sh inside each job |
| pooch | 1.9.0 | `trace-a-difference` | a script fetches a file and stops when the address gives another one | `pip install pooch==1.9.0` | BSD-3-Clause; ran on a file that was changed at its address |
| dvc | 3.68.0 | `trace-a-difference` | keeps an outside file with its address and checksum beside the code | `pip install dvc==3.68.0` | Apache-2.0; import-url and update ran on a file that was changed at its address; the change is not announced |
| reuse | 6.3.0 | `trace-a-difference` | names every file without a licence | fetched, `uvx reuse@6.3.0` | GPL-3.0-or-later and others; ran on an invented repository of 14 files; does not see whether a licence may be given |
| frictionless | 5.21.0 | `trace-a-difference` | columns and types of a table in a file that programs read | fetched, `uvx frictionless@5.21.0` | MIT; described two small tables |
| Quarto | 1.9.0 | `revise-existing-text` | one file of numbers for a report, slides and a web page | one file from its releases on GitHub | MIT; Word and PowerPoint made twice from one file of numbers; the words beside the numbers stay |
| pytest-regressions | 3.1.1 | `check-a-model` | a stored table as reference, compared with a tolerance | `pip install pytest-regressions` | MIT; ran on an example; without a tolerance a relative change of 5e-6 passed and 2e-5 failed |
| scoringrules | 0.12.0 | `check-a-model` | scores for whole distributions, also for several places together | `pip install scoringrules` | Apache-2.0; ran on invented forecasts that were too narrow, right and too wide |
| statsforecast | 2.0.1 | `check-a-model` | simple rival forecasts, tested by moving the date forward | `pip install statsforecast` | Apache-2.0; ran on three invented daily series; the first start takes a minute |
| pytest | 9.2.0 | `study-design`, `check-a-model` | runs the rules written for Hypothesis | fetched, see hypothesis | MIT; ran the template measure_to_try.py |
| skills | 1.12.2 | nothing, it installs the skills | installs skills for Claude Code and Codex, one copy for both | fetched, `npx skills@1.12.2` | MIT; installed at a commit, twice, checked, updated and removed in an empty home folder: no double entry, nothing left behind |
