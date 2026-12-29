# How these skills are built, and how to change them

## What goes where

An assistant can be told things in four places. They cost differently and bind differently, and most trouble comes from putting something in the wrong one.

| Place | Loaded | Holds | Example |
|---|---|---|---|
| Instruction file (`CLAUDE.md`, `AGENTS.md`) | always | what applies to every task and has no exception worth the context: what the assistant may do without asking, how sure a claim has to be, what must never leave the machine | "No 'no difference' without a basis" |
| Skill | when the task calls for it | how to do one kind of work well: the questions to ask, their order, the reasons | how to find out whether a "no difference" holds |
| Project knowledge | when looked up | facts and decisions of one project | which baseline year was decided, and why |
| Script, hook, test | when run | what a program checks better than a reader | does every number in the text still stand in the source |

A rule does not become a skill by being moved into `SKILL.md`, worded as advice or given an example. "Keep the project's notes up to date" is a rule. How to tell what is worth keeping, where it belongs, how two notes that clash are settled and how an old one is retired is an ability, and that is what a skill can hold. The test: take the sentence away and ask whether the reader would do the work worse, or only be less obliged. Conventions of one team and facts of one project are neither; they go into a team profile or stay in the project.

Three consequences follow, and the trials in [verification.md](verification.md) bear them out as far as they go.

- A sentence in the instruction file costs context in every session, also those where it is not needed. Moving ten specialised sentences out saved about 5 % of one such file and did not change the work in the cases tried.
- A skill is advice. It opens with "what follows is what usually helps", and an instruction file wins where they differ. So a permission, a limit on what may be claimed, or anything that has to hold in a two-line reply stays in the instruction file. Guidance on how to carry out one kind of analysis belongs in a skill.
- A mistake that is mechanical and keeps coming back is not cured by more text in either place. It wants a check that fails loudly, which is why some skills ship scripts.

## How a skill is written here

- **It works alone, and does not do alone what others do well.** It works where none of our rules exist and can be installed by itself. That is no reason to write again what a published skill or an ordinary program already does. Where one does the job, `SKILL.md` calls it **at the step where it is needed**, with the exact command or the name of the skill, says what to keep from this page when the two differ, and says what remains undone when it is not there and a reader would take it for done. A script of ours that covers part of the same ground calls it itself (`figure_check.py` calls figure-gate) and goes on without it.
- **Judgement with its reason.** A step says what it is for and when it applies. Words such as "always" and "never" are kept for the few things without exception, because an assistant follows an absolute into the cases where it is wrong.
- **Short by default.** `SKILL.md` is read whole every time the skill opens, so it holds the moves that change the outcome and stays below 20,000 characters where it can. After a context summary Claude Code keeps the first 5,000 tokens of a skill, so in the longer ones the steps needed at the end of the work stand before the parts that are needed on one occasion, and `check_repo.py` says what would be lost. This is a default with a reason and not a limit: what is needed on one occasion goes into `references/`, and a skill is not cut below what the work needs. **A page that is only mentioned is not read.** In 197 real session files of the last week of December 2026 `findings-from-results` was opened in 11, `research-report` in 8 and `study-design` in 5, and none of them opened a page behind it. So a part moves out only when the request itself shows that its occasion has come (a caption, a script for a talk, a rerun, a paper that has to get shorter), and a short table at the top says for which request to open which page before answering. With such a table or line at the top 33 of 33 trial sessions opened the right page (two large models, eleven requests); a small model followed it in 6 of 68, so what must not be missed stays on the main page. Two or three sentences with the core of the page stay behind. When one skill was shortened by a third, each removed idea was traced back to the experience it came from, and those that carried real experience were put back. One published collection reports in its own notes that it grew a rule for every fault it met, nearly doubled in six weeks and had to be rolled back, which is the other way to get it wrong.
- **The description decides whether it opens.** It names the situations and the words people use ("why did this change?", "is it finished?"), and says what the skill is not for, in at most 300 characters, because both tools cut what stands after that when many skills are installed.
- **A command stands where it is needed, runs without options, and says what it gives that reading does not.** Assistants read a skill and then write their own check when the bundled one asks for things they do not have at hand. After one script was changed to need nothing but the two files, it was used.
- **Two texts for two readers.** `SKILL.md` is for the assistant at work. `README.md` is for a person who decides whether to use the skill: an example, the parts, what was tested, what was not.
- **Experience names its reach.** Where it holds, where the opposite holds, and whether it is the team's, a published source's or added in writing. A remark about one case is not a principle, and the skills were gone through once for that alone (see section 5 of verification.md).
- **English text, output in the user's language.**
- **Invented examples** from varied fields. No names, paths, numbers or findings of a real project.
- **A hand-over that can be checked.** Where a skill has something to open or run, its last section asks the reply to say what was opened or run and what it showed.
- **Borrowed ideas are restated and credited** in [sources.md](sources.md). Published sentences and code are not copied in. A file that follows the structure of a published source closely says so near its top, and the source's licence notice goes into `THIRD_PARTY_NOTICES.md`. An earlier version of this page said that the README names a tool that does the job. The assistant does not read the README, so for months good tools were listed and never called.

## Which kind of sentence

What was going wrong decides the form, an idea taken from `writing-skills` in obra/superpowers (MIT). When a step is forgotten, put a slot for it into the template or the script. When the product has the wrong shape, describe the right one or show it. When the reason was not seen, give the reason and a case. A ban is for the few things that somebody does on purpose and must not.

## When a script belongs in a skill

At first a script was added when the assistant had written the same small program many times, a wrong result would look like a right one, and no installed tool did the job. A scan of three months of sessions counted exact replacements with a count check in 155 of them, finding a phrase in a PDF in 131, checking quotations and numbers against a source in 53. So there were 28 scripts in December 2026, 13,700 lines and 5,400 lines of tests, kept by one person.

Then their use was counted. In the first four days 21 of them were never called in real work, also in sessions that had opened the skill: four sessions opened `findings-from-results`, and none ran its script. The assistants wrote their own few lines, fitted to the table at hand, and those gave the same figures. Run on the same input, ten to thirty lines of pandas, shell or PyMuPDF, a mature tool, or a fresh reader with one question did as well as nearly all of them, and in two cases better.

Lines in the text have a price as well. An outside look on 29 December 2026 found 29 quiet faults in the blocks that `SKILL.md` and `references/` offer for copying, because nothing tested them: a list cut after eight rows that hid the ninth, a guard that always reported success, 12.5 accepted for 125. And in 26 sessions the assistants took the idea and wrote their own; blocks of more than a few lines were rewritten or passed over. So a block in the text is short, shows an idea, and has a test that cuts it out of the text and runs it (`tools/regressions/`).

A program is worth its upkeep in three cases: something is written down now and read weeks later (what a result was made from), two processes must not get in each other's way (a batch), or the same look is needed at hundreds of files (numbers in many notes). A script stays or is added when one of these holds, and all of the following:

- a dozen lines that an assistant writes or copies from `SKILL.md` do not do it, shown on the same input;
- no tool with users, tests and releases does it, looked for again and not from memory;
- it is called in real work, or an ability people need is lost without it. What nobody has called after some weeks is looked at again;
- what it finds cannot be seen by looking, or it has to act safely where no one is watching (a restart after a crash).

What it leaves out is said, and what it once knew about where faults hide goes into the text, since that outlives the program.

What stays out of a skill: code for one project's data formats (it belongs in that project), checks that should run on every file whether or not anyone asks (a hook or a test in the project), and anything a mature tool already does (`SKILL.md` calls it).

A script here rests on a mature library where that makes it short (PyMuPDF, python-pptx), with the dependency named in its first lines so that `uv run` fetches it, and says plainly what is missing when it is not there. Everything else is the standard library. Each starts with a docstring that ends by saying what it cannot tell you, returns a status code that means something, and has a `test_<name>.py` beside it with invented inputs.

## Five ways to deal with what exists

Asked for each ability inside a skill, and not for the skill as a whole:

| | When | Here, for example |
|---|---|---|
| Use it as it is | it does the job, and nothing of ours changes how it is used | equivalence tests, sample size, units, Word and PowerPoint files, tracked changes, replies to reviewers |
| Use it and add to it | it does the mechanical half, and the judgement is ours | how many repeats (theirs), whether the comparison can carry the claim (ours); how to draw (theirs), what to compare with what (ours) |
| Join several | the job has steps that different tools do best | a revision: `git diff --word-diff` for what changed, an outside program for what the change broke elsewhere, `docx` to show it |
| Take over an idea, and say so | the idea is right, and the thing around it does not fit (forced steps, a second provider, a private format) | the fresh reader who gets only the text and the raw files |
| Build | nobody has it, or what exists fails on our inputs | what still stands after a rerun; an old number that survives elsewhere in the deck; the person's own words told from those of other agents |

**One fact, one place.** Which skills of others are used, at which commit and with which content, stands in `skills-lock.json`. The installer `skills` writes that file and can restore from it, so nobody types a commit or a checksum. Which programs, in which version, stands in the table of [companions.md](companions.md), with what each is for and what to mind. The texts, the READMEs and the plugin entries repeat parts of the two, and `tools/check_repo.py` fails when a command, a plugin entry or a table row names another version, another address, or a skill that the others do not have. It does not read prose, and not whether a program is listed with everybody who calls it. Until 29 December 2026 the same facts were typed by hand in five places, and five faults sat there: a commit where a checksum belonged, a command that fetched the newest state, a licence that had changed in November, a plugin whose address nobody compared, and a list of which one entry could vanish unseen.

A command names its version (`npx jscpd@5.4.4`), because without one it runs whatever was published last; for one of these tools that was a day old. What an update brings is a new version to look at and not a better one by itself. Installing, updating, finding out what is there and what has moved is left to the installer and to the plugin commands of the two tools; three programs of ours that did parts of it are gone.

**Few by default.** The assistant sees one list of all skills, about 1 % of the context, and each description takes room from the others. So only what comes up often is in the plugins. A skill of which we need nine words is not called, and the nine words stand in our text.

**How a skill of others gets used.** Two cases, and they want different things from us. When it is made for the whole request (answer the reviewers, read one paper closely, how many schools), it opens by itself and ours should stay closed: do not write a description that competes, and do not repeat its content. When it is one step inside a larger job (a test for a sentence, units, layouts of runs), our page has to call it at that step.

An outside skill comes with habits. Many force a fixed order of steps, ask for records nobody wanted, send text to a service, or ask to be cited. The hand-over says which part to take. The person's own rules go before all of it.

## Changing or adding

1. Look first whether somebody has solved it: installed skills, GitHub, ordinary programs. Run the candidate on the same input as ours before judging either.
2. Where a change answers a fault, watch the fault happen without the new text first, on a real or invented task. If it does not appear, the text may not be needed. This is a check against adding words that do nothing, not a condition for writing down experience: what a person has learned over years belongs in a skill before an assistant has failed at it in front of you.
3. Look for what can go before adding. Ask which existing sentence was meant to cover the case and why it did not.
4. Put the change at the step where it is needed, with its reason.
5. Run `python3 tools/check_repo.py`.
6. Ask what a trial would decide. If the answer is nothing, read the products of two runs and leave it. Otherwise `python3 tools/run_eval.py <skill> --runs 5`, with `--outside FOLDER --arms none,outside,ours,both` when the question is what ours adds to somebody else's. It starts Claude Code sessions, which cost money or quota. A case is a folder under `evals/` with `prompt.md` (the request as a person would write it), `files/` and `expected.md` (what a good product does, written before any product exists, one point for each bullet). Do not tune a text until it scores: a sentence goes in because the work is better with it, and the key is only one way of looking. For writing a new skill, `writing-skills` in obra/superpowers and `skill-creator` by Anthropic say how to watch the fault first and how to test the description.
7. Correct the skill's `README.md` and, if a number changed, [verification.md](verification.md). Both are edited in place and say what holds now.

## Layout

```
skills/<name>/SKILL.md        judgement, read by the assistant when the task calls for it
skills/<name>/README.md       for people: what it is for, an example, its parts, its limits
skills/<name>/references/     opened at one step
skills/<name>/templates/      filled in
skills/<name>/examples/, assets/   one case whole, sample figures and decks, with the script that makes them
skills/<name>/scripts/        run; each with its test
skills/<name>/evals/          invented cases with expected answers
tools/run_eval.py             runs the cases with and without a skill, also beside skills of others, on top of `claude plugin eval`, and judges
tools/check_repo.py           copies each skill alone and checks form, paths, versions and all script tests there
tools/regressions/            one file for each quiet fault that was found, also in blocks meant for copying
skills-lock.json              skills of others that ours call, written by the installer `skills`
docs/companions.md            the same for people, with the programs: who calls it, for what, what to mind, what happens without it
docs/                         this page, what was checked, where ideas came from
```
