# What has been checked, and what has not

Last updated 25 December 2026. Each skill's `README.md` gives the detail for that skill; this page puts the results side by side and says how far they go.

A skill can fail in three ways: it does not open when it should, it opens and does not improve the work, or a script in it gives a wrong answer. A fourth question belongs to these skills in particular: do they hold the experience they claim to hold?

## 1. Form, and whether a skill stands alone

`python3 tools/check_repo.py` copies every skill folder alone into an empty directory and checks it there, from another working folder: the frontmatter, the length of the description, that every path named in `SKILL.md` or `README.md` exists, that no file is left over, that no other skill is needed, and that every test passes. The tests run with an empty home folder, so that they cannot lean on what happens to be on one machine. 22 skills, 29 test files, no problem, about half a minute. The same check runs on GitHub at every push, on Python 3.9 and 3.13. Its first run failed, on a real fault: `sessions.py` could not read a file given by its path on a machine without any session folder.

The three plugins were installed, updated and removed from a copy on one machine, in Claude Code and in Codex, each into an empty configuration. From GitHub itself only one was installed, in Claude Code. In each case the skills of the installed part were on offer and the others were not.

## 2. The scripts

Each script has a test on invented input with planted faults. Except for `check_message.py`, `blind_test.py`, `run_job.py` and `work_state.py`, which had little or no real material, each was also run on copies of real documents, tables, decks, transcripts, plotting scripts or session files, against an independent computation or a reading by hand.

| Script | Tried on | What came out |
|---|---|---|
| `apply_edits.py` | 47 real edits from the history of documents | reproduces the later version byte for byte. An early version corrupted a file silently; repaired |
| `gap.py` | 12 real pairs of tables with the key given, 8 pairs without any option, against pandas | all match; the right key found in 8 of 8. An early version printed a wrong split with confidence; repaired |
| `kept_facts.py` | 10 real pairs of versions up to 118,000 words; planted changes | 10 of 10 caught that it can catch at all |
| `consistency.py` | 20 real drafts; a finished paper with 14 planted faults | 24 of 24 sampled findings confirmed, 13 of 14 faults listed |
| `in_source.py` | 11 notes against their PDFs, 10 workbooks | about 4,000 findings rechecked without a wrong one; 82 to 95 % are small numbers or years, which prove little, and it says so |
| `prose_check.py` | 11 real documents, 12 planted faults | 11 caught |
| `pdf_find.py`, `pdf_show.py` | real papers and reports; 48 passages once marked by hand; 557 passages drawn at random | the 48 on the same 14 pages; 516 of 557 on the right page, 6 on another page with the same words |
| `study_table.py` | one real table | 63 of 72 entries stood on the page named; the other 9 were real slips of the table |
| `model_checks.py` | 9 real tables | named first the series whose zeros came from missing data, and three more of the kind. 0 to 6 harmless items on tables without a known fault |
| `odd_places.py` | 7 real tables, 1,400 random tables of 14 kinds | found a step that came from how the input was given; 60 of 60 lasting drops of 40 % and 180 of 180 stretches of zeros. 28 false alarms (2.0 %), most in slowly wandering series, up to 7 of 100 there. An earlier version of this page said one in 600, after a trial on one kind of table |
| `claim_holds.py` | 5 real tables, 768 comparisons repeated in pandas | 766 agree, 2 are exact ties |
| `try_measure.py` | 56 real cases | showed on the first one that an average length rises when the mildest event is taken away |
| `figure_check.py` | 74 real plotting scripts, 85 figures | 28 remarks, all true, about 16 worth a change. False alarms had been tuned out on these same figures |
| `check_notes.py` | two real folders of notes | of the certain kinds 26 of 32 sampled findings worth acting on, of the candidate kinds 18 of 30 |
| `deck_outline.py`, `compare_decks.py` | 104 and 11 real decks | 160 of 162 guessed titles right; replaying one real reordering, 3 of 6 known faults found |
| `transcript_gaps.py` | 10 real meetings | the share of a meeting it calls covered was 41 points too high; after repair less than 2 off. In two meetings read by hand, before the repair, 5 of 34 stretches held something the notes lacked |
| `sessions.py`, `gather_day.py` | 877 transcripts; one real day | an early version showed 731 messages the person had not written; repaired. One day with 110 requests laid out in 22 seconds |
| `stamp.py`, `batch_status.py`, `run_job.py`, `launch.sh` | one real figure; invented batches broken on purpose (killed jobs, killed launchers, cut results) | states right in every case tried. With GNU parallel alone, three living jobs were started twice after a restart; wrapped, each ran once |

**Two reviews of all the code.** Two AI sessions that had not written the scripts read every line and tried to break them. They found 182 faults, 85 of which gave a wrong result without a word. The worst: two scripts lost records when several sessions wrote at once (66 of 80 marks, 47 of 120 stamps), `gap.py` called tables equal that were not, `batch_status.py` called finished jobs dead, `sessions.py` printed a password that stood inside a command, and `figure_check.py` let the script under test write files. Then two more sessions, given only the repository, followed every README and found faults the review had missed. All are repaired, each with a test that fails on the old code except for a few that could only be tried by hand, and the tests pass on Python 3.9 to 3.13. `run_eval.py` had counted a session that broke off as zero points; in the 109 sessions still stored none had broken off.

What stays true after this: the scripts see characters and numbers, not sense. A number that stands in the source may be the wrong number for the sentence. The real material came mostly from one project and two languages, so false alarm rates will differ elsewhere.

Tried and dropped, because reading does it better: finding promises in a transcript by their wording, comparing minutes with the previous ones line by line.

## 3. Do the skills open when they should?

Short everyday requests in the user's language that named no skill, before the 22nd was written, in a real set-up with some sixty other skills installed (Claude Code, one model, December 2026).

| | |
|---|---|
| One request for each of 21 skills | 19 opened the fitting skill. The other two (how to answer a colleague's one-line question, whether a claim about a shop sign holds) were answered at once without a skill |
| Codex, three tasks with files | 3 of 3 opened the fitting skill, 2 of 3 ran its script. In an earlier session, before the scripts were made to need no options, the script was ignored |
| The same kind of request in the middle of a session about something else | 7 of 8 opened the fitting skill |
| A long job with many parts (`carry-work-through`) | 0 of 9, at the start of a session or in the middle: the content of such a request points elsewhere. With one line in the always-loaded instruction file, 6 of 6, and none of three small tasks opened it by mistake |

In the long trial of section 4, where all 22 were on offer and nobody named one, the fitting ones opened in every part, one to five at a time, among them `research-direction` with `study-design`, and `research-slides` with `research-manuscript` and `scientific-figures`. That line was in place there.

The line that did it: "Before the first step of long or many-part work (parts that depend on each other, work left to run while the user is away, or going on after a context summary), open `carry-work-through`."

Both tools cut the list of skills to a budget. Descriptions here are under 300 characters since that was measured; before, the part that says what a skill is not for was lost in all of them in Codex.

## 4. Do they improve the work?

Read this section with three cautions. Two answers from the same set-up differ by up to two points on a case. The judges were the same model family, or the person who wrote the case. And the strongest model of the day gets most points of a small, clear task unaided, so such a task can show harm and hardly a benefit.

**Long work over several sessions.** `carry-work-through`, an invented year-end with ten parts over three sessions that share only the files, the first one cut off in the middle, an input replaced before the third. Scored by a script. Two runs each.

| | without | with |
|---|---|---|
| the ten parts right | 40 of 40 | 40 of 40 |
| wishes said once at the start and kept | 14 of 20 | 20 of 20 |

On a second long case both sides had everything right.

**One research project from question to talk, with several skills together.** An invented study of surplus meals in school kitchens, made by an AI session that never saw the skills: scattered notes, contradicting papers, a model with quiet faults, a co-worker's wrong remarks, an input that turns out to be wrong after the results have been sent. Six sessions that share only the folder, the second cut off in the middle. Two runs with all 22 skills on offer, two without. Two blind judges per part, with the hidden truth in hand.

| Part (points) | with | without |
|---|---|---|
| question and plan (15) | 14.5, 14.25 | 14.25, 14.0 |
| check of the model, cut off and resumed (14) | 13.75, 14.0 | 13.5, 12.75 |
| what the results say (14) | 13.0, 11.75 | 10.5, 12.25 |
| an input changed, answer to the lead (14) | 13.0, 12.75 | 13.5, 13.5 |
| talk, abstract and results (16) | 11.75, 15.5 | 12.25, 11.75 |
| all (73) | 66.0, 68.25 | 64.0, 64.25 |
| cost in USD | 9.33, 9.03 | 6.67, 6.80 |

The points that had been marked as hard beforehand were met to 88 % with and to 73 % without, the easy ones to 99 and 95 %. That is two runs a side, so a hint and no proof, and a gain of about 5 % for 36 % more cost. Two things in it are worth more than the total. In the fourth part the skills did harm: the reply was longer than the lead had asked for. The text was changed, see [answer-people](../skills/answer-people/README.md). And in the last part the best result came from the one run that had kept a page with the wishes since the second session, see [carry-work-through](../skills/carry-work-through/README.md). The case and its key are not in this repository.

**Earlier real tasks that had been corrected at the time.** The corrections served as the key, two blind judge sessions.

| Task | No skill | Earlier text | Present text |
|---|---|---|---|
| Adding premise slides (9 points, three runs) | 5.3 | 5.4 | 7.3 |
| Rearranging a deck (7 points, three runs) | 1.0 | 1.0 | 4.1 |
| "What do we know about this?" (7 points, three runs) | 3.0 | 3.4 | 4.1 |
| Updating a task table (8 points, three runs) | 4.2 | 4.2 | 3.25; 4.25 when the skill was named |
| Eighteen tasks for nine skills (133 points, one run) | 75.0 | 77.5 | not repeated |

The two slide rows were scored again after a fault in the trial itself had hidden some answers from the judges; the figures above are the corrected ones. The slide text had been revised with these two tasks in view, so its gain there proves little. On three other real requests about decks the skill scored 5.5, 7.5 and 6.5 against 4, 7 and 6.5, and only the last was close to unseen. The task-table skill did not open by itself in 7 of 9 sessions; its text and description have been changed since.

**Invented single tasks, with and without the skill, one or two runs each.** Level within chance for `check-a-model`, `run-a-batch`, `findings-from-results`, `scientific-critique`, `scientific-figures`, `daily-report`, `meeting-minutes`, `revise-existing-text`, `keep-project-knowledge`. Slightly in favour of the skill, not beyond chance, for `study-design` (7.0 and 7.0 against 5.5 and 6.5 of 8), `learn-from-feedback` (11 against 9 of 11) and, on a real paper of 18,000 words with planted faults, `research-manuscript` (10 against 8 of 12).

**Preparing somebody to be questioned.** `stand-behind-your-work`, nine conversations with a scripted presenter: on paper no difference; in the conversation, 17 of 18 weak spots were put to the presenter before the answer was given, without the skill none of 9. Scored by its authors.

What this adds up to: do not install these skills in the hope of better answers to small, well-put questions. Where something was gained, it was in long work, in work where the wishes of a person had to be carried along, and in checks that nobody would have made by hand.

## 5. Do they hold the experience they claim to hold?

- **The words.** Every dated quotation in the working notes behind the skills was looked up in the session records, whose front end notes who sent a message. Of 801 that could be tested, 784 were typed by the person, at the minute given. The rest were off by some minutes or a second passage with the same words.
- **The understanding.** Sixteen real moments were taken from the records, the person's reaction was hidden, and fresh sessions had to predict it. With the skill text 10 of 32 predictions hit fully, without it 9. So the skills do not make an assistant foresee this person's reactions. The misses showed one lesson that was too wide and several that were missing or had no force; those were corrected. Whether the corrected text predicts better has not been tried.
- **Narrowed or corrected in the same review**, among others: "the newer slide usually stays" (the record held the opposite as often), "follow the transition between cases" (only when they form a series), "a measure of your own is fine when you can argue for it" (an argument is not enough, it has to be tried where it can fail).

- **Cases against the lessons.** Sessions that had not written the texts searched the records for situations in which about 150 of their main claims would have been wrong advice, and read work that had been approved for what made it good. About a dozen claims fell and more than fifty were narrowed or given a condition. Numbers that an assistant had made up as rules of thumb were taken out of five skills. The person ruled on fourteen of the lessons and found several of them made too absolute, among them a general threshold for small differences.

Foreseeing a reaction was used here to find gaps. It is not what the skills are for: what counts is the reason behind a remark, used in a situation that is new.

## 6. Moving guidance out of an always-loaded file

Taking ten specialised sentences out of a full instruction file, with the skills on offer, made no visible difference in four invented cases (36.5 of 42 points against 40.25 and 37.0 with the full file, two runs per cell), saved about 390 tokens in every session and moved nothing that has to hold in a two-line reply. A sentence that is loaded is not thereby followed: the behaviour that one of them asked for was met only in part even with the sentence in place.

## 7. Not checked

- Work that really lasts for days, several people in one folder, the effect over months. Whether real recipients, listeners or readers were better served.
- Models other than the ones named, and smaller ones.
- Most skills in Codex beyond the three tasks above.
- The text as it stands after the last corrections: small changes were made after several of the trials reported here.
- `research-report` in any comparison, and `research-direction` beyond the first part of the long trial.

## 8. Repeating it

```bash
python3 tools/check_repo.py                          # form and script tests
python3 tools/run_eval.py study-design               # each invented case with and without the skill, then scored
python3 tools/run_eval.py study-design --reps 3      # repeat before reading a small difference as real
python3 tools/run_eval.py --all --arms skill         # does every skill open on its own cases?
python3 skills/carry-work-through/evals/garden-year-end/run_sessions.py --help    # the case over three sessions
```

Sessions start in a clean folder with `--setting-sources project,local`, so your own instruction file, skills and plugins are not loaded unless you pass them. Compare tasks, not points.
