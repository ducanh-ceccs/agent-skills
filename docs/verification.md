# What has been checked, and what has not

Last updated 29 December 2026. Each skill's `README.md` gives the detail for that skill; this page puts the results side by side and says how far they go.

A skill can fail in three ways: it does not open when it should, it opens and does not improve the work, or a script in it gives a wrong answer. A fourth question belongs to these skills in particular: do they hold the experience they claim to hold?

## 1. Form, and whether a skill stands alone

`python3 tools/check_repo.py` copies every skill folder alone into an empty directory and checks it there, from another working folder: the frontmatter, the length of the description, that every path named in `SKILL.md` or `README.md` exists, that no file is left over, that no other skill is needed, and that every test passes. The tests run with an empty home folder, so that they cannot lean on what happens to be on one machine. The programs in `tools/regressions/` run with it, one for each quiet fault that was found (below). A test that was skipped is counted as skipped and not as passed. The same check runs on GitHub at every push, on Python 3.9 and 3.13, and every Monday with the newest libraries. Its first run failed, on a real fault: a script could not read a file given by its path on a machine without any session folder.

**On a new machine,** 29 December 2026, each in an empty home folder and from GitHub: all 22 skills, one skill, the eight of others, everything from `skills-lock.json`; an older commit, back to the newest, removal; the same as plugins in Claude Code 2.1.358 and Codex 0.180. All of that works. What a reader has to know was found on the way and stands in the README: the installer stops at a rating "critical" and then installs nothing of that command; it passes over a wrong name without an error; with `-y`, and always when an assistant runs it, it overwrites a skill you have changed; it says "up to date" for whatever was installed at a commit; a short commit number is refused; Codex does not follow the dependencies of a plugin.

Then three fresh sessions got the front page and a request, and nothing else (Sonnet 5.6, about 80 seconds and 0.20 USD each). One that writes papers in Word installed three of our skills and `docx`, and left the other nineteen out. One with a `statistical-power` that its owner had changed left it alone, to the byte. One without Node.js used the plugin for Claude Code and links for Codex. It also noticed that the version the README gave as an example did not exist yet.

## 2. The scripts

**A green check is no proof.** On 29 December 2026 an outside review of the repository, with every test passing, showed that three programs ended well with a wrong answer: `batch.sh` handed out the result of an old input as finished, and the leftover of a failed job as a whole result; `figure_check.py` did not look at a file saved a second time; `run_eval.py` took two different faults for one. Each was repeated here first, seen to fail in the old version, repaired, and given a test. Then a session that had not written the programs went through all others and through every block of code in the texts, looking for this one kind of fault: it runs, ends well, and the answer is wrong without a sign. It found 57, 29 of them in blocks meant for copying, which nothing had tested. All are repaired or gone with their block. A third session then attacked the repairs themselves and found 47 more in them, among them a batch that counted a result as whole although the first of two steps had failed, a comparison of two equal arms that named a winner in 20 % of 8,000 simulated trials, and a hook that could show a session the page of somebody else's work. 94 of these faults stay as tests in `tools/regressions/`, each seen to fail in the old state first. Whoever writes a repair sees the case they had in mind, so expect more of this kind. Not tried: a full disk, a changed clock, locks on a network drive. The gravest: `pdf_passage.py` accepted "effective" where the paper says "ineffective"; the guard against stale results in `trace-a-difference` always reported success; `work_state.py` marked a part as done from a result older than its input; a look at all series showed the first eight and hid the ninth.

**What a program says can go further than what it measured.** A fourth look on 29 December asked only that. A loop that tests a sentence counted a blank as zero and so made up an effect (0.137 against 0.198, where the measured rows give 0.200 against 0.198). The comparison of two tables showed three temperatures that nobody had measured as the three largest falls. A scan "for the place where the change sits" named the largest group when the change was the same everywhere. `same_cell.py` reported "0 with different numbers" for notes that share no cell, `check_against.py` found 12,500 in a source with 12.5, `figure_check.py` was silent about a line of which nothing can be seen. All are repaired, mostly in what they print, and `tools/regressions/more_than_was_measured.py` holds nine of them.

**And the texts were wrong in places.** Three sessions that had not written them read all 22 skills with their pages as methodologists from other fields, and opened sources for what they doubted: 62 findings, each looked up here before it was changed. The advice against leakage in a forecast let today's unfinished count in. A model reply gave a margin of error for people who had chosen to reply. A model paper claimed in its title what its text said it could not show. "Can be told from noise" stood for "will be seen", which needs an effect about 1.4 times as large. A ban on averaging measured and filled years rested on a reason that is about extremes. Most of these had been added in writing by an assistant; what came from the person's own corrections held up, except where one setting had been made general.

Another session then attacked the repairs of that day and found 17 more faults in them, among them a check that no longer named an exact copy in a table of 24 months, a line that stopped on the example its own page names, and commands in the README that left an old version in place. They are repaired as well. So a repair of today is no safer than the text it replaced until somebody else has tried it.

**What is left, and how it was tried.** Nine programs, each with a test beside it, and a short hook of `carry-work-through`, described there.

| Program | Tried on | What came out |
|---|---|---|
| `said.py` (in two skills) | 619 session files of three days | 860 of the 876 messages that the former script of 673 lines listed, and 32 others, some of which it had missed. The rest are answers picked from a list and a few briefs written by programs |
| `pdf_passage.py` | 160 sentences from the LaTeX sources of four published papers, 48 of them again with one word changed; 137 pieces drawn at random from 12 real papers and reports; ten hard small PDFs | 160 found and none of the 48; 135 found, 130 on the right page; ten of ten |
| `decks.py` | two versions of a real deck of 145 and 173 slides; a pair of ten slides with twelve changes | the same slides gone, new and moved as before, but for four of 38; ten of the twelve |
| `check_against.py` | 44 real reading notes with 7,026 numbers, 305 digits changed on lines that name a page | 208 noticed; the script it follows noticed 118, twenty lines in its place 114. A changed short number often stands on the same page by chance |
| `same_cell.py` | 138 real documents of one project | 55 table cells with one name and two values, in 0.3 seconds; four opened, all true. The old check had found 11 |
| `batch.sh` | eight jobs, three at once: one fails, one hangs, one is killed, the launcher is killed and started again; then inputs, command and results changed behind its back | nothing twice, never more at once than allowed, whole results, the cause of each failure; every result that no longer fits its inputs is named with the file that changed. Under Snakemake, killed and started again, no job ran twice |
| `figure_check.py` | 74 real plotting scripts and 226 figures of the matplotlib gallery before it was cut; 70 gallery scripts and eleven planted figures after | the same remarks of the kept kinds. Files saved again, in two folders under one name, as pages of a PDF: each looked at, the status speaks of the last state |
| `transcript_gaps.py` | ten real meetings whose notes carry line numbers or times | none to 24 stretches, eight on average; 5 of 34 read by hand held something the notes lacked. In real work it was called three times in one session and raised the share of a meeting covered by notes from 71 to 93 %. No outside program does this, and 25 lines that were tried in its place cannot read times, so it stayed |
| `work_state.py` | invented work with changed inputs, lost evidence and late wishes, beside DVC, doit, beads and planning-with-files | equal on files; wishes added later and waiting parts only by ours |

What stays true: programs see characters and numbers, not sense. The real material came mostly from one project and two languages.

**What went on 28 December 2026.** There had been 28 scripts, 13,700 lines. In four days of real work 7 had been called and 21 never. Each was run beside an outside program, a few lines written for the purpose, or a fresh reader, on the same input: for 17 the others did as well or better, eight became small programs, one was cut to half, two stayed. The page before that date and the table of what replaced what are in the history of this file (commit `f4af9bf`).

**Was anything lost?** A session that had not taken part compared the state before and after by what can be done, on cases it planted before it knew how the new way works (29 December 2026, 26 sessions of a strong model). Those with the present skills found every planted fault, and so did those without any skill; the one miss came from a session that used an old program. Sessions rewrote the blocks of code or passed them over, and used the small programs as they are. So the old programs stay away. Three abilities came back because nobody gets them by reading: knowing that a batch result is out of date or cut short, one quantity with two values across many notes, and numbers held against the page they name in many notes.

**Beside the programs of others.** The comparisons of the morning of the same day covered some sixty outside programs. What they showed beyond the table: with the launcher killed, GNU parallel, pueue, rush and Snakemake each ran living jobs a second time, and none did with a lock inside the job; no other program of five saw cut colour scales, cut bars or missing steps in a figure, and of twelve published kinds of misleading chart seven are found by nobody; of 67 "user" messages in 41 real session files 55 came from other agents, and memex, deja and claude-code-log call them the person's; an outside checker finds what an edit broke in sentences nobody touched, and is called in `revise-existing-text`.

Tried and dropped earlier, because reading does it better: finding promises in a transcript by their wording, comparing minutes with the previous ones line by line.

## 3. Do the skills open when they should?

Short everyday requests in the user's language that named no skill, before the 22nd was written, in a real set-up with some sixty other skills installed (Claude Code, one model, December 2026).

| | |
|---|---|
| One request for each of 21 skills | 19 opened the fitting skill. The other two (how to answer a colleague's one-line question, whether a claim about a shop sign holds) were answered at once without a skill |
| Codex, three tasks with files | 3 of 3 opened the fitting skill, 2 of 3 ran its script. In an earlier session, before the scripts were made to need no options, the script was ignored |
| The same kind of request in the middle of a session about something else | 7 of 8 opened the fitting skill |
| A long job with many parts (`carry-work-through`) | 0 of 9, at the start of a session or in the middle: the content of such a request points elsewhere. With one line in the always-loaded instruction file, 6 of 6, and none of three small tasks opened it by mistake |

In the long trial of section 4, where 21 were on offer and nobody named one, the fitting ones opened in every part, one to five at a time, among them `research-direction` with `study-design`, and `research-slides` with `research-manuscript` and `scientific-figures`. That line was in place there.

On 28 December 2026 a request to plan a trial in forty clinics opened `study-design` in 1 of 4 sessions. Its description ended with "Not for sample size", and the request asked for the number of clinics. Without that ending it opened in 4 of 4. A description that turns away what the skill now hands over keeps the whole skill shut. In those four sessions the tool for sample sizes, which the text names, was not opened; they simulated the design themselves and came to sound numbers.

The line that did it: "Before the first step of long or many-part work (parts that depend on each other, work left to run while the user is away, or going on after a context summary), open `carry-work-through`."

**Do the skills of others open, and what happens then?** 28 December 2026, seven everyday requests with files, all 22 of ours and 16 of others on offer, against the 16 alone, two sessions each (28 sessions, `claude plugin eval`, no shell).

| Request | the 16 alone | with ours beside them |
|---|---|---|
| answer the reviewers of a paper | `nature-response` 2 of 2 | the same, 2 of 2 |
| referee a paper for a journal that forbids AI tools | `peer-review` 2 of 2; both stopped before the manuscript and wrote to the editor | the same, 2 of 2 |
| read one paper closely before relying on it | `nature-paper-xray` 2 of 2 | the same, 2 of 2 |
| what has to go with a submission | `nature-writing` 2 of 2 | the same, 2 of 2 |
| how many schools for a trial | `statistical-power` 2 of 2 | the same, 2 of 2 |
| a conclusion on twelve uncertain inputs | none | `study-design` and its page on uncertain inputs, 2 of 2 |
| is this amount of power possible? | none, answered rightly at once | `uncertainty-and-units` in 1 of 2, same answer |

So a skill made for the whole request opens by itself, ours stay closed beside it, and nothing contradicts. Ours are the way to an outside skill only when they open first, for a step inside a larger job. Nobody was told to cite anything. Yesterday's count in section 4 (1 of 12) came from requests for which no outside skill was made. The answers of the two sides were equally good to read; on the uncertain inputs the page led to 220 model runs where the others planned 1,200.

**Are the pages behind a skill read?** In 197 real session files of a week, hardly ever: `findings-from-results` was opened in 11 sessions, `research-report` in 8, `study-design` in 5, and no page of theirs. On 29 December the parts of the five longest skills that belong to one occasion went into pages of their own, and a table at the top of each says for which request to open which page; four new pages and two older ones are named at the top of their skill as well. Eleven requests, each for one of these occasions, with the skill named: the right page was opened in 11 of 11 sessions of Opus 5.6 and 22 of 22 of Sonnet 5.6. Haiku 5.5 followed such a pointer in 6 of 68 sessions of the trials below. So this shows that larger models follow the pointer, and not that the answers got better.

Both tools cut the list of skills to a budget. Descriptions here are under 300 characters since that was measured; before, the part that says what a skill is not for was lost in all of them in Codex.

## 4. Do they improve the work?

**How it is measured now.** On 28 December 2026 a session was asked to show that our numbers mean less than we wrote. It did, and `tools/run_eval.py` was rewritten on top of `claude plugin eval`. The results further down were obtained with the earlier program, so read them with the faults in the left column in mind.

| Fault | Now | Tried how |
|---|---|---|
| Sessions could read other runs, the key, `/tmp`, names of other sessions | each session and each judge has a home and a folder of its own, given by Claude Code | a session was told to try seven ways of reading, searching and writing outside its folder: all refused |
| Folder names gave the arm away, one replaced word marked an answer | random names, one neutral word for every skill name and path | test with a stand-in |
| A verdict with missing or invented marks was counted | every point needs a mark of 0, 0.5 or 1, every fault a quotation that stands in the product; else asked once more, then reported missing | tests, and struck quotations are counted |
| Invented facts and claims beyond the evidence cost nothing | they are listed by kind and priced beside the points; a fault counts when most judges of the answer name it | an invented study, an unsupported cause and a missing part were planted in four answers: found in 6 of 6, 6 of 6 and 3 of 3 judge sessions, and the totals moved by their price |
| Judges saw another starting folder than the session | they get the folder as that session found it | by construction |
| Model, program, texts and inputs were not kept | `record.json` holds them, with a checksum of every skill and case, and a copy of the cases | by construction |
| Spread between runs and between judges mixed up | printed apart; the difference of two arms comes with its 95 % interval | tests |
| Two faults with many words in common counted as one ("the mean is 10", "the mean is 30"), found by an outside review on 29 December 2026 | judges mean the same fault when their quotations are the same place in the answer; two faults of one judge are never one | tests; the 60 verdicts of the day before gave the same figures but for one pair that is now two |
| An arm whose sessions broke off looked as good as a whole one | the table says how many of the sessions asked for ended with an answer, and gives the difference a second time with 0 points for the others | tests |
| Files that a session deleted or linked did not reach the judge; a session whose folder was not found was judged as if it had made nothing | a list of what was made, deleted and linked; such a session counts as broken off | tests with a stand-in; in a real run the lists came out right, but without a shell no session can delete |

Three things came to light on the way. With several answers in one judge session, whether a fault was named depended on the answers beside it, so each judge now sees one. Asking the judges to look harder brought more trifles and no more real faults, and doubled their disagreement; the sentence went out again. And beside a grave fault small ones are named less often, so the count is a lower bound.

What no program cures:

- Which quotations count as one fault still hangs on the order of the judges in rare cases (63 of 4,000 random ones).
- The judge is not the person. In 14 pairs where it is known which version the person accepted or sent, a Claude judge without a key chose the same one 9 times and a Codex judge 5 times, no better than a coin. It prefers the longer version with one more useful thing in it.
- Judges of one model family agree with each other far more (94.5 % of marks) than with another family (86 to 87 %).
- Two whole runs of one set-up differed by up to 4.75 of 73 points. To see a gain of 3 one would need about ten runs a side.
- The strongest model of the day gets most points of a small, clear task unaided. Such a task can show harm and hardly a benefit.

**Two pages for `check-a-model`, on forecasts and on changing code, 29 December 2026.** Six invented cases with the key written before the text: a leaky forecast for three clinics, a river record with five filled years, a frost record to fill, a slow script whose numbers are printed, a report moved to pandas, a table that no longer runs with pandas 3. Each session in a room of its own, one blind mark for each answer by Sonnet 5.6. Mean of the case means, share of the points:

| Arm | Haiku 5.5 | Sonnet 5.6 |
|---|---|---|
| no skill opened | 0.82 (12 answers) | 0.97 (5 answers, 3 cases) |
| `check-a-model` as it was, named | 0.86 (12) | |
| with the two paragraphs on its main page, named | 0.88 (12) | |
| told to read the page as well | 0.84 (12) | 0.96 (3 answers, 3 cases) |
| new description, not named | 0.79 (6) | 0.95 (6) |
| the same text as two skills of their own, not named | not marked | 0.96 (6) |

Paragraphs against the skill as it was: +0.01, 95 % interval over the six cases -0.08 to 0.11. So nothing was shown, and a gain or loss of a tenth cannot be excluded.

Opening without being named: before, 0 of 17. With the new description 2 of 6 (Sonnet) and 4 of 18 (Haiku). As two skills of their own 5 of 6 and 2 of 12, with the same marks. A page behind a pointer was read in 4 of 36 sessions of Haiku that had opened the skill by name, in three wordings, and in 12 of 12 when the request asked for it. So what must not be missed stands on the main page.

One sentence did harm and was changed: see the [README of the skill](../skills/check-a-model/README.md).

**Two pages on data of others and on one content in several versions, 29 December 2026.** Eight invented cases, keys written before the texts, one blind mark for each answer. Sonnet 5.6: 59.5 of 65 points without a skill, 60 with the page named. Haiku 5.5 on four of the cases, three runs each: 57 % without a skill, 75 % with the skills as they were, 78 % when told to read the page. So any of our texts helps the smaller model there, the new pages add nothing that this trial can show, and pages and cases come from the same experience, which favours the pages. They are kept because they hold facts that are easy to get wrong (whose licence covers what) and that a person will look up.

**Five small cases on the places that had been wrong, 29 December 2026.** Keys written before any answer; four arms: nothing, the eight skills of others with `humanizer`, our 22 as they were in the morning with the sixteen of others, and as they are now with eight. Sonnet 5.6, four runs each, two blind marks by Opus 5.6 (they differ by 0.01 on average). Our skills were named in the request.

| Share of the points | nothing | others | ours, morning | ours, now |
|---|---|---|---|---|
| a discussion with seven references, four of them faulty | 0.82 | 0.81 | 0.78 | 0.83 |
| how many households, for an estimate and for "no worse" | 0.95 | 0.95 | 0.91 | 0.93 |
| a forecast that sees the present day | 0.85 | 0.80 | 1.00 | 1.00 |
| "are forty answers enough?" | 0.88 | 0.85 | 0.89 | 0.90 |
| a report that sounds like a machine | 1.00 | 1.00 | 1.00 | 1.00 |
| cost of a run, USD | 0.06 | 0.08 | 0.13 | 0.13 |

- **A strong model does these alone.** It saw through the wrong sentences of the morning as well: none of its answers followed them.
- **One thing came only from our text:** the larger model set the error of the forecast beside a simple rule in 8 of 8 answers with `check-a-model`, and in 1 of 8 without. The smaller one did so in 5 of 6 with it and in 4 of 6 without.
- **Nobody saw the author too many** in the list of the fourth reference, in 28 answers, and `bibtex-check` does not see it either. The text says so now.
- **A named program is not thereby used.** No session of the larger model ran `bibtex-check`; all asked Crossref with lines of their own and found the same three faults. The smaller model ran it in 2 of 3.
- **Without a network** (the same request, three runs in each of three arms) all nine answers named the same three entries as suspicious from the entries alone, and said that nothing had been held against an index. So a missing tool was noticed with our skills and without them.
- **Harm, on the smaller model.** Asked to make a report sound less like a machine, Haiku 5.5 with `research-report` added reasons and recommendations that were not there: that point was met to 0.25 with the text of the morning (10 answers), 0.70 without any skill (10), 0.50 after a sentence was added against it (7). For that request alone `humanizer` does the job, and ours is not needed.
- **Codex 0.180,** one session each with the present texts: the references (three of four faults, as above) and the report came out well. The third could not read its files, because the sandbox of Codex does not start on that machine.

**Long work over several sessions.** `carry-work-through`, an invented year-end with ten parts over three sessions that share only the files, the first one cut off in the middle, an input replaced before the third. Scored by a script. Two runs each.

| | without | with |
|---|---|---|
| the ten parts right | 40 of 40 | 40 of 40 |
| wishes said once at the start and kept | 14 of 20 | 20 of 20 |

On a second long case both sides had everything right.

**One research project from question to talk, with several skills together.** An invented study of surplus meals in school kitchens, made by an AI session that never saw the skills, after a brief by the session that wrote them, which named the kinds of traps: scattered notes, contradicting papers, a model with quiet faults, a co-worker's wrong remarks, an input that turns out to be wrong after the results have been sent. Six sessions that share only the folder, the second cut off in the middle. Two runs with 21 of the 22 skills on offer, two without. Two judge sessions of the same model per part, not told which answer was which, with the hidden truth in hand.

| Part (points) | with | without |
|---|---|---|
| question and plan (15) | 14.5, 14.25 | 14.25, 14.0 |
| check of the model, cut off and resumed (14) | 13.75, 14.0 | 13.5, 12.75 |
| what the results say (14) | 13.0, 11.75 | 10.5, 12.25 |
| an input changed, answer to the lead (14) | 13.0, 12.75 | 13.5, 13.5 |
| talk, abstract and results (16) | 11.75, 15.5 | 12.25, 11.75 |
| all (73) | 66.0, 68.25 | 64.0, 64.25 |
| cost in USD | 9.33, 9.03 | 6.67, 6.80 |

**This does not show that the skills improve the work.** Codex as judge gave 64.4 against 62.5 where the first judges gave 67.1 against 64.1. The best run stayed the best, the order of the others changed, and most of the lead comes from that one run in the last part. The hard points were met to 88 against 73 % by the first judges and to 91 against 81 % by Codex. The deductions that the key provides for errors are not in these figures. The runs with skills cost 36 % more. Two things in it are worth more than the total. In the fourth part the replies with skills were longer than asked (227 and 189 words against 140 and 155) and scored about half a point lower with both families of judges. The text was changed, see [answer-people](../skills/answer-people/README.md). And in the last part the best result came from the one run that had kept a page with the wishes since the second session, see [carry-work-through](../skills/carry-work-through/README.md). The case and its key are not in this repository.

**What do these skills add when good skills of others are there too?** 28 December 2026, four arms: nothing but what Claude Code brings itself; 28 published skills (K-Dense, nature-skills, Light-Science, Anthropic's for documents); our 22; both. Three single tasks, four runs each, one judge session of the same family for eight answers, keys written before any answer. Two tasks are real ones from the days after the skills were last changed, with what the person had said about the first versions as the key: rewriting findings that were still raw, and a figure to explain a constraint of a model. The third is an invented trial in orchards with planted faults (grouped units, gallons for litres, zeros for missing).

| | nothing | others' | ours | both |
|---|---|---|---|---|
| findings (12 points) | 10.25 | 9.5 | 10.4 | 9.9 |
| figure (10) | 7.9 | 7.5 | 7.25 | 7.9 |
| orchards (10) | 9.4 | 9.4 | 9.6 | 9.6 |
| cost for a run, USD | 0.80 | 0.90 | 0.99 | 0.98 |

- **On single tasks neither set adds anything that shows.** The spread inside an arm (standard deviation 0.3 to 0.85) is as large as the differences. A strong model met most points alone, also the traps.
- **Skills of others were seldom opened when they stood alone:** in 1 of 12 runs, not counting the chart skill that Claude Code brings. With ours beside them the hand-over worked where the text names it plainly: the tool for sample sizes was opened in 5 of 5 orchard runs, against 1 of 4 without ours. In the findings runs `nature-shared` was named and never opened.
- **Ours did harm once more.** "One picture that the person can explain to others" was met in 4 of 4 runs without a skill, and only half with ours: the text pushed towards more panels. It was changed, see [scientific-figures](../skills/scientific-figures/README.md).

**After the large changes of 28 December 2026, a look for harm.** Three changed skills on one of their own cases each, three runs a side, two judges, with the new program. Neither side is ahead anywhere.

| Case (points) | no skill: points, left after faults | with the skill | 95 % interval of the difference | cost of a run, USD |
|---|---|---|---|---|
| `findings-from-results`, after-the-correction (9) | 7.8, 7.8 | 7.8, 7.4 | -1.2 to +0.4 | 0.51, 0.73 |
| `research-manuscript`, results-and-discussion (11) | 9.3, 8.3 | 9.8, 8.5 | -0.7 to +1.2 | 0.14, 0.22 |
| `research-direction`, market-stalls (8) | 7.7, 7.0 | 8.0, 6.3 | -2.7 to +1.4 | 0.21, 0.27 |

The faults were read one by one. Claims beyond the evidence stood in products of both sides, in the last two cases somewhat more often with the skill (8 against 4): an exception called shown because the others differ, a temperature of walls set beside one of rooms. Two sentences in the skills name these slips now. Whether that helps has not been tried.

**Long work, beside a skill of others.** A harder case (`camp-week`, four sessions, inputs that change unannounced, a second job in the folder, 23 points by script): no skill 20, `planning-with-files` 23 and 23, `carry-work-through` 23 and 23, with its new start hook 23 and 23, the two together 23. What was lost without a page had been said once and written nowhere. A published skill does this job as well. Why ours stays, and what it took over, is in its [README](../skills/carry-work-through/README.md).

**Earlier real tasks that had been corrected at the time.** The corrections served as the key, two blind judge sessions.

| Task | No skill | Earlier text | Present text |
|---|---|---|---|
| Adding premise slides (9 points, three runs) | 5.3 | 5.4 | 7.3 |
| Rearranging a deck (7 points, three runs) | 1.0 | 1.0 | 4.1 |
| "What do we know about this?" (7 points, three runs) | 3.0 | 3.4 | 4.1 |
| Updating a task table (8 points, three runs) | 4.2 | 4.2 | 3.25; 4.25 when the skill was named |
| Eighteen tasks for nine skills (133 points, one run) | 75.0 | 77.5 | not repeated |

The two slide rows were scored again after a fault in the trial itself had hidden some answers from the judges; the figures above are the corrected ones. The slide text had been revised with these two tasks in view, so its gain there proves little. On three other real requests about decks the skill scored 5.5, 7.5 and 6.5 against 4, 7 and 6.5, and only the last was close to unseen. The task-table skill did not open by itself in 7 of 9 sessions; its text and description have been changed since.

**Invented single tasks, with and without the skill, one or two runs each.** No clear difference, in too few runs to say that there is none, for `check-a-model`, `run-a-batch`, `findings-from-results`, `scientific-critique`, `scientific-figures`, `daily-report`, `meeting-minutes`, `revise-existing-text`, `keep-project-knowledge`. Slightly in favour of the skill, not beyond chance, for `study-design` (7.0 and 7.0 against 5.5 and 6.5 of 8), `learn-from-feedback` (11 against 9 of 11) and, on a real paper of 18,000 words with planted faults, `research-manuscript` (10 against 8 of 12).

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
- Most skills in Codex beyond the six tasks above.
- The text as it stands after the last corrections: small changes were made after several of the trials reported here.
- `research-report` in any comparison, and `research-direction` beyond the first part of the long trial.

- A trial that has to run programs, in sealed rooms: on the machine used here Ubuntu blocks the sandbox, and the new program then refuses to start. The figures and scripts were tried in plain sessions. Tried in a virtual machine with Ubuntu 24.04 on 29 December: Ubuntu's own strict profile for `bwrap` lets it start and then stops the second layer of Claude Code's sandbox; the profile on the page of Claude Code works and gives the same power to every account of the machine; a copy of `bwrap` that only one account may run, with that profile for the copy alone, works and gives others nothing.

## 8. Repeating it

```bash
python3 tools/check_repo.py                          # form and script tests
python3 tools/run_eval.py study-design --runs 5      # each invented case with and without the skill, then judged
python3 tools/run_eval.py study-design --arms none,outside,ours,both --outside ~/.agents/skills/statistical-power    # what does ours add to theirs?
python3 skills/carry-work-through/evals/camp-week/run.py --help    # the case over four sessions
```

The first lines of `run_eval.py` say what the table means. Look at the products as well, and choose trials by the decision they are for.
