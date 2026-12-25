# What has been checked, and what has not

Last updated 25 December 2026, after a second round on the same day (section 7).

A skill can fail in three ways: it does not open when it should, it opens and does not improve the work, or a script in it gives a wrong answer. These are checked differently, and to different depths. This page says how far each went.

## 1. Form, and the scripts

`python3 tools/check_repo.py` checks every skill (frontmatter, length, that each reference, template and script is named in `SKILL.md` and exists) and runs every test file.

| Script | In | What its test covers |
|---|---|---|
| `gap.py` | `trace-a-difference` | cases only one side has, blanks kept apart, the three parts adding up to the gap, tolerance, names matched after folding, a key that repeats |
| `stamp.py` | `trace-a-difference` | two results sharing one record, a changed input, a result that is gone, secrets masked in the command, the status code, records written by the first version |
| `sessions.py` | `build-on-past-work`, `daily-report` | both session formats, copied history printed once, sub-agent files, a secret-like line, an interrupted tool call, a request never answered, a broken line |
| `deck_outline.py` | `research-slides` | show order against file order, no title, repeated title, crowded slide, hidden slide |
| `in_source.py` | `research-report` | quotations and numbers found as written, found after a named adjustment, not found |
| `prose_check.py` | `research-report` | unwanted characters outside code and links, placeholders, table rows with a missing cell, links to missing files, heading jumps, cutting a section |
| `pdf_find.py` | `learn-from-literature` | a phrase broken across lines, page numbers, a page range |
| `apply_edits.py` | `revise-existing-text` | a replacement that matches nothing, one that matches twice, two that overlap, nothing written unless all fit |
| `kept_facts.py` | `revise-existing-text` | a number that lost its percent sign, a new number, a dropped citation, a dropped negation, .docx and LaTeX |

The tests use small invented inputs. They show that each script does what it says on those, not how often it gives a false alarm on a long real document. Two published scripts were tried on real-looking input during the comparison and gave false findings, so the same should be expected here until use shows otherwise.

Two faults were found in `stamp.py` by running it on invented cases in this round, and repaired: a second result with the same file stem silently replaced the inputs of the first, and `check` returned a failing status for any stamp written without a script, which made the status useless as a gate.

## 2. Do the skills open when they should?

Trial of 25 December 2026. Four invented cases, each a short request in the user's language that named no skill (for example "the yearly spoilage came out at about 6 %, lower than I expected, is the model sound?"). Claude Code, one model, sessions started in a clean folder so that only the files of the trial were loaded.

| Skills on offer | Sessions | Sessions in which a skill was opened |
|---|---|---|
| The eighteen of this repository | 28 | 27, each time one that fits the case (`study-design`, `findings-from-results`, `check-a-model` with `trace-a-difference`) |
| Thirteen published skills on the same subjects | 8 | 0 |
| None | 16 | |

So short, natural requests do reach these skills. The comparison with the published set says something about how their descriptions are written, not about their content: they were never opened, so their content was not tried.

The cost of having the eighteen on offer is their descriptions, about 3,000 tokens at the start of every session in which the list is not trimmed.

## 3. Do they improve the work?

Not shown beyond chance, in either of two small trials.

**Trial of 24 December 2026: nine skills on 18 earlier tasks.** Each task had been done before and then corrected by the person who asked, and the corrections served as the key. Every task was run without a skill, with the skill of this repository, and for five skills with the closest published one, 48 sessions in all. Two blind judge sessions scored each answer against the key.

| | Without a skill | With ours | With the closest published one |
|---|---|---|---|
| All nine skills, 133 key points | 75.0 | 77.5 | |
| The five skills that have a close published alternative | 44.25 | 48.0 | 46.25 |

By skill, ours against none: `scientific-figures` 8.5 against 6.25 of 14, `research-manuscript` 9.75 against 8.0 of 15, `scientific-critique` 10.5 against 9.5 of 15, `study-design` 13.0 against 11.75 of 18, `findings-from-results` 11.0 against 10.5 of 17, `daily-report` 7.5 against 6.75 of 12, `explain-clearly` 7.0 against 7.0 of 11, `research-slides` 5.75 against 7.75 of 16, `build-on-past-work` 4.5 against 7.5 of 15.

How to read it:
- Two answers from the same set-up differed by 0.83 points per task on average and by up to 1.75. Only two differences in the table are larger than that on a single task: one for figures in favour of the skill, one for `build-on-past-work` against it. That skill has since been rewritten (see section 5).
- The 133 key points are not 133 observations. Points of one task rise and fall together, and several tasks came from one piece of work. The unit is the task, and there were two per skill.
- The estimate of chance comes from six sessions that had to be run again after a fault in the trial's own guard, so it is not a clean measure of run-to-run variation.
- The skill was named in the request, so this trial says nothing about whether it opens by itself.
- Every session also loaded the full instruction file of the person whose tasks these were, which already held much of the same guidance. The trial therefore compares "rules" with "rules and skill", and cannot show what a skill does for someone without those rules.
- The judges were the same model family as the sessions they judged.

**Trial of 25 December 2026: the four invented cases of section 2.** Here the question was whether guidance can move out of an always-loaded instruction file into skills and an on-demand file without the work getting worse. Five arrangements, two runs each, plus twelve more runs on the one case that looked different at first. Sum of key points met over the four cases and two runs, out of 42:

| Instruction file | Skills on offer | Points | Context at the first step (tokens) |
|---|---|---|---|
| Full | none | 37.0 | 20,960 |
| Full | ours | 40.25 | 23,920 |
| Ten sentences moved out | ours | 36.5 | 23,540 |
| Ten sentences moved out | none | 35.0 | 20,570 |
| Ten sentences moved out | thirteen published skills | 37.5 | 22,820 |

- The key points aimed at the ten sentences were met as often without the sentences as with them, in three of the four cases. In the fourth, the first two runs suggested a drop. Six runs per arrangement did not confirm it (3.67 of 5 on average with the full file and 3.67 without the sentences).
- Even with the sentence in the always-loaded file, the behaviour it asks for (setting every element of a plan against the decision in force) was met only in part in most runs of that case. Having a sentence loaded is not the same as having it followed.
- Moving the ten sentences saved about 390 tokens of always-loaded context, about 5 % of that file. The skills' descriptions cost about eight times that.
- Cost and time were the same across arrangements: about 0.5 US dollars and one minute per session.
- With two to six runs per cell, only large differences would show. None did.

**Runs of `tools/run_eval.py`,** in sessions with no instruction file at all. On the invented case of `check-a-model`: 9 of 10 points without the skill, 9 of 10 with it. On the two cases of `build-on-past-work`, twice each: 8.5 and 9.0 of 11 without, 10.0 and 9.5 with, and 8.5 and 8.5 of 9 without, 9.0 and 9.0 with. The model used gets most points of these cases unaided, so they can show that a skill does harm and can hardly show that it helps. Harder cases are needed for that.

## 4. Not checked

- Codex. The skills are installed there and nothing was measured.
- Any model other than the one used in the trials.
- Most skills by themselves, without any instruction file. `tools/run_eval.py` makes this possible and has been run for one skill.
- The effect over weeks of real work, which is what matters and what no trial here measures.
- False alarms of the scripts on long real documents.
- Seven of the eighteen skills have been in neither trial: `research-direction`, `learn-from-literature`, `learn-from-feedback`, `answer-people`, `meeting-minutes`, `research-report`, `revise-existing-text`. `meeting-minutes` was tried on two cases when it was first written, and that pilot is not reported here. `check-a-model` and `trace-a-difference` were only in the second trial, where they opened by themselves.

## 5. Changes made because of a result

- `build-on-past-work` was cut from about 2,400 to about 1,700 words after it scored lower than no skill. Reading the scored answers showed three causes: the move "fill a gap from what is in your hands" sat in the middle of a long paragraph and was missed, a line about warning of imminent harm led the assistant to reorder the user's priorities, and "what do we know about this?" was answered with a list of which notes exist. All three were changed. The rewrite was then run on the skill's two invented cases, twice each, beside the earlier text and no skill, with one blind judge session per case: 10.0 and 9.5 of 11 on the first case (earlier text 10.0 and 10.0, no skill 8.5 and 9.0) and 9.0 and 9.0 of 9 on the second (earlier text 8.5 and 8.5, no skill 8.5 and 8.5). So the cut did no harm there, and both cases sit near the ceiling. The earlier tasks on which the skill lost have not been run again.
- The hand-over paragraph of `scientific-figures` used to end with a sentence that read as a reason not to run automatic checks. It now asks for them first and for the look after.
- Ten sentences were taken out of the owner's always-loaded instruction file after the second trial.

## 6. Repeating it

```bash
python3 tools/check_repo.py                          # form and script tests, a few seconds
python3 tools/run_eval.py study-design               # each invented case with and without the skill, then scored
python3 tools/run_eval.py study-design --reps 3      # repeat before reading a small difference as real
python3 tools/run_eval.py --all --arms skill         # does every skill open on its own cases?
python3 tools/run_eval.py study-design --rules my_instructions.md   # the same, with your instruction file loaded
```

Sessions start in a clean folder with `--setting-sources project,local`, so your own instruction file, skills and plugins are not loaded unless you pass them. The score is the share of the points of `expected.md` that a blind judge session finds met. Compare tasks, not points, and run a task several times before trusting a difference.

## 7. Second round, 25 December 2026

**The scripts on real material.** Until this round every script had only seen small invented inputs. Each was then run on real documents, tables, decks and session files (copies), against an independent computation or a hand reading, and with faults planted in copies of real documents. This found faults the invented tests had not, and all those named here are repaired, with an invented miniature of each in the test files.

| Script | Tried on | Worst fault found |
|---|---|---|
| `apply_edits.py` | 47 real edits from the history of documents, which now reproduce the later version byte for byte | it corrupted a file silently, with status 0, when the text held a line of `====` or a block was mistyped |
| `kept_facts.py` | real before-and-after pairs up to 531 KB; 10 planted faults | a changed year inside a list of years gave status 0; the largest pair took 646 seconds and now takes under one |
| `gap.py` | 12 real pairs of tables against an outer merge in pandas, 34 odd cases, 8 million rows | a wrong split printed with confidence: columns shifted when a quoted cell held a doubled quote, and the output said the tables agreed. Now 12 of 12 pairs match |
| `sessions.py` | an independent reader over 877 transcripts, 15 sessions by hand | 731 messages shown were not the person's (written by a front end, other agents or a schedule), and replies to the assistant's questions were missing |
| `deck_outline.py` | 104 real decks, 3,751 slides, against a library for .pptx files | almost no slide of these decks has a title placeholder, so it printed "(no title)" nearly everywhere. It now guesses the title and marks the guess; 160 of 162 guesses read by hand were right, on one house style |
| `pdf_find.py` | PDFs of several kinds, with reading notes that cite pages as known answers | it found none of 18 real sentences that run over a page break, because a header sits between the halves (now 17). A fully scanned PDF now ends with status 2, not "no hit" |
| `in_source.py` | seven notes against their papers; about 4,000 numbers rechecked | no wrong "found" among them, but 82 to 95 % of the numbers found were small numbers or years, which stand almost anywhere. They are now marked weak |
| `prose_check.py` | real reports; 12 planted faults | empty headings reported as duplicates; 11 of 12 planted faults caught |
| `stamp.py` | a copy of a real figure script and its input | a large input shared by many stamps was read once per stamp on check |

What stays true after this: these scripts check characters, not sense. A number that stands in the source may be the wrong number for the sentence, a quotation that is found may be used unfairly, numbers that survive an edit do not show that the meaning did. Each script now says so in its output as well as in its docstring. False alarm rates were read on samples from one project's documents, in two languages, and will differ elsewhere.

**Codex.** All skills appear in Codex with their descriptions, and all scripts run under the Python that Codex's shell uses. Only one real session could be run: on the test machine the Codex sandbox cannot start a shell, so nothing more was measured. That session opened the fitting skill by itself and then wrote its own code instead of running the skill's script. Codex gives the model no base folder for a skill, so every skill with scripts now says that paths start at the folder of its `SKILL.md`. Codex also cuts each description at about 310 characters, which loses the "Not for" part of all of ours.

**Two skills on the real tasks they had lost.** The four earlier tasks were run again three times each, with the owner's present instruction files loaded and the skill not named, and scored blind by two judge sessions against the corrections the owner had made at the time.

| Task | No skill | Earlier text | After the cut | After the restore |
|---|---|---|---|---|
| "What do we know about this?" (7 points) | 3.0 | 3.4 | 4.7 | 4.1 |
| Updating a task table (8 points), skill not named | 4.2 | 4.2 | 3.1 | 3.25 |
| The same, skill named | | 3.4 | | 4.25 |

- On the first task `build-on-past-work` opened by itself every time, and the rewritten text is more than a point above no skill.
- On the second it did not open by itself in 10 of 12 sessions, so the unnamed columns mostly compare no skill with no skill and show the spread (2.25 to 5.0 between single runs). Named, the earlier text is below no skill, as in the first trial, and the present text is level with it. The fault is repaired; a gain is not shown.
- Of the 45 ideas cut the day before, each was traced to the record it came from: 14 were experience that had been lost and were put back, 21 were still carried, 10 were elaboration.

| Task | No skill | `research-slides` before | after the revision |
|---|---|---|---|
| Adding premise and literature slides (9 points) | 5.4 | 5.1 | 6.9 |
| Reordering a deck (7 points) | 1.0 | 1.0 | 3.7 |

One run of three in each column of the first row produced no readable answer and is left out. The revision was written after reading the key of these two tasks, so its gain here is expected and proves little. What the reading showed is worth more: three sentences of the skill had argued for moving away the very slides the lead had asked for, and the skill's experience came from result talks, not from talks that have to make the case for a study.

**Three new skills** (`carry-work-through`, `keep-work-on-course`, `run-a-batch`) come from a reading of 3,822 of the owner's messages, which found these to be the largest abilities no skill carried. On their own invented cases they open by themselves (11 of 12 sessions) and score as no skill does, within half a point either way. Those cases are single requests that the model handles well unaided. What the skills are for, hours of unattended work and a batch that runs overnight, has not been tested.

**Rules.** Six on-demand rule files were gone through sentence by sentence. Plain duplication is rare (nine sentences, 78 words, removed). About two thirds of the text is requirement or convention that has to stay binding. The methods found in them were added to the skills first, so that removing them from the rules later loses nothing.
