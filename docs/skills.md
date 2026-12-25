# The skills, one by one

For each skill: the problem it takes on, what is its own, how it stands beside published skills, what is in the folder, and how far it has been tested. The trials are described in [verification.md](verification.md) and the sources in [sources.md](sources.md).

On 25 December 2026 every skill then in the set was held against the two or three closest published skills, read in full with their scripts and references, with four possible outcomes: use theirs, build on theirs, keep ours and use their tools, or keep building ours. No skill was replaced. Three sub-tasks were handed to published skills (close reading of one paper, journal format and submission package, a full reader for broken-off sessions), and for most skills the gain was a template, a procedure or a check taken over. That judgement rests on reading and on running their scripts, not on a measured difference in the quality of work.

## Thinking about the research

### `research-direction`

**The problem.** Research questions that grow out of whatever results happen to exist, a measure that quietly replaces the subject, and lists of options in which an aim, a question and a method stand side by side as if they were alternatives.

**Its own part.** How to tell a question an outsider would ask from one that only serves the runs already made; developing the ideas a person already has before offering new ones; closing with a choice.

**Beside published skills.** The procedure for checking earlier work and the card for an idea set aside come from `light-idea`. `light-idea` starts from a reading library and aims at a paper idea. It is the better choice when that is the situation.

**In the folder.** `SKILL.md` (102 lines); references: `checking-earlier-work.md`, `examples.md`; templates: `positioning-note.md`; 1 invented case.

**Not for** designing the comparison once the question is set, or for writing findings from finished results.

**Tested.** In neither trial.

### `study-design`

**The problem.** A comparison that cannot carry the claim made from it, a baseline that already contains the effect, a value borrowed from another country or paper without asking what it stood for, and more runs when the design is what is missing.

**Its own part.** Requirements before methods; trying to break the comparison on paper; a borrowed value treated as a decision with its own grounds; the order of runs. Written for model and simulation studies.

**Beside published skills.** The design note and the table of rival explanations follow `light-design` and K-Dense `hypothesis-generation`. For experiments with subjects or machine-learning benchmarks `light-design` is the stronger base. Assignment, sample size and tests are left to K-Dense `experimental-design`, `statistical-power` and `statistical-analysis`.

**In the folder.** `SKILL.md` (120 lines); references: `choosing-a-value.md`, `examples.md`; templates: `design-note.md`, `method-map.md`; 3 invented cases.

**Not for** assigning or counting subjects, statistical tests, or choosing the question itself.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 13.0 with the skill, 11.75 without, of 18 key points. The closest published skill, `light-design`, scored 13.75. All three are within what two runs of one set-up differ by. In the trial of 25 December it opened by itself in every session whose case called for it.

### `learn-from-literature`

**The problem.** Papers that are cited and not learned from: nobody asked why the authors chose their design, whether that reason exists in one's own case, or what the paper could not show.

**Its own part.** Carrying a design to your own problem; telling apart what is worth doing, worth reporting and worth a headline; what to do when studies handle one step differently.

**Beside published skills.** Reading by what carries each claim follows `nature-paper-xray`, which is more concrete for the close reading of a single paper and is the one to use for that. Finding and downloading papers is left to K-Dense `paper-lookup` and `literature-review`.

**In the folder.** `SKILL.md` (113 lines); references: `examples.md`, `notes-and-review-record.md`, `ways-to-show.md`; scripts: `pdf_find.py`; 1 invented case.

**Not for** finding or downloading papers, a claim-by-claim reading of one paper for its own sake, formatting references, or running a systematic review.

**Tested.** In neither trial.

### `scientific-critique`

**The problem.** Claims accepted or attacked without a check, a long list of faults in which the decisive one is lost, and one's own work defended or given up by reflex when questioned.

**Its own part.** Choosing the one or two questions most able to bring a conclusion down; weighing how wrong, how consequential and how urgent a fault is; one standard for the lead, the reviewer, the assistant and the published method; what to do when questioned.

**Beside published skills.** The complete-check procedure follows `devils-advocate`, the reviewer brief follows `requesting-red-team-review`. Formal peer review is left to K-Dense `peer-review`.

**In the folder.** `SKILL.md` (106 lines); references: `complete-check.md`, `examples.md`; templates: `independent-review-brief.md`; 1 invented case.

**Not for** carrying out comments on a text, a formal peer review or response letter, or tracing why two numbers differ.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 10.5 with the skill, 9.5 without, of 15 key points.

### `findings-from-results`

**The problem.** Many numbers and charts and no understanding; a pattern that was built in reported as a result; "no difference" and "no effect" written without evidence; a finding carried to a setting where its mechanism may not hold.

**Its own part.** Exploring before judging; what makes a result a finding; wording a claim by what was tested; merging and ranking findings for someone outside the project.

**Beside published skills.** The note on what a calculation leaves open follows `light-analysis`, which is stronger on the numerical side of simulation and optimisation and weaker on finding a pattern without a hypothesis. Statistical tests are left to K-Dense `statistical-analysis`.

**In the folder.** `SKILL.md` (137 lines); references: `examples.md`, `exploring.md`, `what-the-calculation-leaves-open.md`; 3 invented cases.

**Not for** planning a study, choosing a statistical test, or tracing a suspected error.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 11.0 with the skill, 10.5 without, of 17 key points. `light-analysis` scored 11.5. In the trial of 25 December it opened by itself in every session whose case called for it.

## Models, results and what was done before

### `check-a-model`

**The problem.** A model, simulation or pipeline that runs without error and does something other than what its user thinks: an input that never arrived, a blank read as zero, a quantity counted twice.

**Its own part.** Looking for quiet faults before a large batch of runs: what every slot means, whether a new mechanism arrived, building the expectation from the inputs before suspecting the code.

**Beside published skills.** No published skill was found that covers this. K-Dense `simpy` has a good method text for queue simulations. Units are left to K-Dense `uncertainty-and-units`. Balance checks and loaders that refuse a blank belong in the project as tests, not in a skill.

**In the folder.** `SKILL.md` (84 lines); references: `examples.md`; 1 invented case.

**Not for** tracing why two numbers differ or one result looks wrong, for choosing what to run, or for software that crashes.

**Tested.** In the trial of 25 December it opened by itself in every session of the case that called for it, and the key points of that case were met with and without it. One run of its own invented case: 9 of 10 with and without.

### `trace-a-difference`

**The problem.** Two results that should agree and do not, a number nobody can trace, and a change whose consequences for earlier statements nobody followed.

**Its own part.** Asking first whether both sides are the same quantity and how large a gap would matter; taking the gap apart and putting it together again with what is left over; saying which earlier statements still stand.

**Beside published skills.** For a single odd result, `investigating-anomalous-results` and `diagnosing-bugs` give a tighter procedure, and two of their moves were taken over. For provenance at the scale of a project, DVC, Snakemake and DataLad do more than `stamp.py`. One published reconciliation script was run and found to ignore its arguments, so `gap.py` was written here.

**In the folder.** `SKILL.md` (96 lines); references: `examples.md`; scripts: `gap.py`, `stamp.py`; 2 invented cases.

**Not for** explaining why scenarios that were meant to differ do so, or for software that crashes.

**Tested.** In the trial of 25 December it opened by itself together with `check-a-model`. Both scripts have tests; two faults of `stamp.py` were found and repaired in this round.

### `build-on-past-work`

**The problem.** Work done twice, a proposal offered as new that was turned down last week, an old decision silently reopened or silently obeyed, and a broken-off session resumed from its last line instead of its first request.

**Its own part.** Holding a list of proposals against the record; the degrees of "it is there"; being bound by a decision or asked for an opinion; weighing an old note by who wrote it and from what.

**Beside published skills.** The block to fill when resuming a session follows `continue-claude-code-work`. Its companion reader of session files is a fuller tool than `sessions.py` and worth installing if broken-off sessions are frequent.

**In the folder.** `SKILL.md` (120 lines); references: `examples.md`; scripts: `sessions.py`; 2 invented cases.

**Not for** papers by others, testing whether a model is right, or tidying project documents.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 4.5 with the skill, 7.5 without, of 15 key points. This was the one clear loss. The skill was rewritten after reading the scored answers, and 14 of the 45 ideas cut were put back after each was traced to its origin. Run again on the two earlier tasks, three times each: on one it opens by itself and scores 4.1 of 7 against 3.0 without; on the other it rarely opens by itself, and when named it is level with no skill (4.25 against 4.2 of 8) where the earlier text was below (3.4).

### `learn-from-feedback`

**The problem.** A correction applied to the one line it was made on, or blown up into a rule; rules that pile up, clash and are not followed; the same mistake coming back.

**Its own part.** Working out what a correction cures and how far it reaches; keeping apart what the person said from what was added; "no new rule" as a valid result.

**Beside published skills.** For a mechanical mistake that recurs, the published answer (`retro`, `poka-yoke`) is to build a check, and the skill now says so. Nothing published deals with what a person meant by a correction.

**In the folder.** `SKILL.md` (110 lines); references: `examples.md`, `from-guidance-to-work.md`; 2 invented cases.

**Not for** carrying out comments on a single text, writing minutes, or judging whether a criticism is right.

**Tested.** In neither trial.

## Working alone, and over a long time

### `carry-work-through`

**The problem.** Work that is handed back early (a question that could have been answered by looking, a stop after each item) or run past what was asked (unrequested changes, a remark taken for an order), and "done" said of something that only ran.

**Its own part.** How a short request is read against what came before; closing, preparing or bringing each open point; what a question costs the person at different moments; what is theirs to decide; the grades of evidence behind "done", and what a claim that something is absent needs.

**Beside published skills.** No published skill was found that does this (about 4,300 descriptions searched, three read in full). Three ideas are restated from `verification-before-completion`, `intent-drift` and `receipts`. Written from 403 of the owner's messages over four months.

**In the folder.** `SKILL.md` (87 lines); references: `examples.md`; 2 invented cases.

**Not for** answering where long work stands or keeping it tied to its question, replying to a third person, judging whether a result deserves belief, picking up old work, or turning a correction into a rule.

**Tested.** Its two invented cases, twice each, in sessions with no instruction file: 8.0 and 8.0 of 8 with the skill against 7.5 and 7.5 without; 10 and 10 of 10 against 9 and 10. It opened by itself in three of four sessions. The cases are single requests and near the ceiling, so they say little about long unattended work, which is what the skill is for.

### `keep-work-on-course`

**The problem.** Long work that drifts from the question it was started for, loses what the person said or decided along the way, and answers "where are we?" with a list of activities.

**Its own part.** A short brief that outlives the conversation; the moments at which to read it again; signs of drift; parking a side issue with a condition; the order of an answer to "where are we?", with findings apart from activity; what a context summary loses.

**Beside published skills.** No published skill was found that does this. Four ideas are restated from `session-guard`, `define-goal`, `status-report` and `executing-plans`. Keeping a project's records up to date is left to rules and hooks on purpose.

**In the folder.** `SKILL.md` (129 lines); references: `examples.md`; 2 invented cases.

**Not for** a daily report to a team, for resuming or taking over old work, or for the last check before calling something done.

**Tested.** Its two invented cases, twice each: 7.0 and 7.0 of 8 with the skill against 7.5 and 7.0 without; 6.5 and 6.0 of 7 against 6.0 and 6.0. It opened by itself in all four sessions. No difference shown, and the cases are single requests, not hours of work.

### `run-a-batch`

**The problem.** A batch of long computations of which nobody can say whether it is finished: jobs dead without an error line, result files that exist and are incomplete, a second copy started beside jobs that were alive, an estimate of the end taken from the plan.

**Its own part.** What a job must leave behind to be watchable; reading the state now from two kinds of evidence; an estimate from the measured rate; one watch for failure, silence and finish; a stop that reaches every queue and a restart from an explicit list; other people's processes left alone.

**Beside published skills.** Published skills on this are bound to machine-learning training or one platform. Three ideas are restated from `experiment-queue`, `batch-script-progress` and `light-experiment`. Schedulers and workflow tools (Slurm, GNU parallel, Make, Snakemake) do the running, and the skill names them.

**In the folder.** `SKILL.md` (112 lines); references: `examples.md`; scripts: `batch_status.py`; 2 invented cases.

**Not for** choosing which runs to do, for debugging what a model computes, or for one short command.

**Tested.** Its two invented cases, twice each: 9.5 and 9.5 of 11 with the skill against 10.5 and 10.0 without; 7.0 and 7.5 of 10 against 6.5 and 6.5. It opened by itself in all four sessions. No difference shown beyond chance.

## Showing and telling

### `scientific-figures`

**The problem.** Figures drawn to look finished before anyone has used a figure to look at the data, and figures that show a result without its cause or its uncertainty.

**Its own part.** Drawing to find out; going back to the records when something looks odd; what one mark stands for; comparing like with like; saying what a band means; reading reactions to a draft.

**Beside published skills.** Plot code, colours and export are left to `scientific-visualization` and `nature-figure`. Their audit scripts and the `iris` preflight found every planted fault on a test figure, so the skill points to them instead of shipping its own. From the SNL-UCSB skill came the habit of checking the file the reader gets and saying what was inspected.

**In the folder.** `SKILL.md` (104 lines); references: `examples.md`, `uncertainty-and-diagrams.md`; 2 invented cases.

**Not for** slides as a whole, small edits such as a label, or a journal's format rules.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 8.5 with the skill, 6.25 without, of 14 key points. Two published collections scored 7.25 and 6.5. One of the two tasks showed the only difference in favour of a skill that was larger than chance.

### `research-slides`

**The problem.** Slides that are a report cut into pages: no line of thought, titles that name topics, everything that was done on show.

**Its own part.** Finding the line of thought before the slides; what the audience knows by now; what is said and what is shown; changing a deck that other people have worked on.

**Beside published skills.** File handling and rendering are left to Anthropic `pptx`. No published script lists the titles in order, which this skill treats as its main test, so `deck_outline.py` was written here.

**In the folder.** `SKILL.md` (142 lines); references: `examples.md`, `team-profile.md`; scripts: `deck_outline.py`; 2 invented cases.

**Not for** designing one figure, written reports, or a small wording fix.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 5.75 with the skill, 7.75 without, of 16 key points. The closest published skill, `academic-pptx`, scored 5.25. Reading the scored answers showed that the skill had argued for moving away slides a lead had asked for, and that it knew result talks and not talks that make the case for a study. It was revised. On the two earlier tasks it now scores 6.9 of 9 and 3.7 of 7 against 5.4 and 1.0 without, but the revision was written with the key in view, so this shows little.

### `explain-clearly`

**The problem.** An explanation that is correct and that the other person cannot use, because it starts from the wrong place or answers a different question.

**Its own part.** Finding out what the person already has; starting from the choice that moves the result most; checking that it arrived.

**Beside published skills.** No close published skill was found. This is one of the skills for which a plain request may do as well.

**In the folder.** `SKILL.md` (76 lines); references: `examples.md`; 1 invented case.

**Not for** a quick fact, line-by-line code, one paper in depth, or a written report.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 7.0 with the skill, 7.0 without, of 11 key points. It has no invented case in `evals/` yet.

### `answer-people`

**The problem.** A reply that answers the words of a message and misses what the sender needs, or that promises what is not the writer's to promise.

**Its own part.** Deciding whether a message calls for an answer, for work or for a question back; keeping notes for oneself apart from the message; commitments.

**Beside published skills.** Published candidates sort a mailbox or fill a form. None decides between answering, doing the work and asking back.

**In the folder.** `SKILL.md` (87 lines); references: `examples.md`; 2 invented cases.

**Not for** judging whether a criticism is right, applying comments to a text, regular updates, or explaining something to the user.

**Tested.** In neither trial.

## Documents

### `meeting-minutes`

**The problem.** An agenda that hides the decisions to be taken, minutes nobody can act on, and versions from several people that have to become one.

**Its own part.** Minutes written before the meeting with updates and points to discuss; recognising a decision; merging versions; a team profile that holds one team's conventions and is meant to be replaced.

**Beside published skills.** `meeting-minutes-taker` only turns transcripts into minutes and checks long recordings more thoroughly. Its method for those is now a reference file here.

**In the folder.** `SKILL.md` (117 lines); references: `examples.md`, `long-recordings.md`, `team-profile.md`; 2 invented cases.

**Not for** daily work updates or full results reports.

**Tested.** Tried on two cases when first written. In neither later trial.

### `daily-report`

**The problem.** A work update that reads like a diary: everything that was done, in order, with the result of the day buried.

**Its own part.** Collecting the whole day before choosing; starting each item from what the work was for; giving room by what was learned.

**Beside published skills.** Nothing published does this better. It is also not shown that the skill beats a few plain lines of instruction.

**In the folder.** `SKILL.md` (98 lines); references: `examples.md`; scripts: `sessions.py`; 1 invented case.

**Not for** meeting minutes or full research reports.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 7.5 with the skill, 6.75 without, of 12 key points.

### `research-report`

**The problem.** A report that follows the order in which the work was done, or lays its sources end to end, and loses conclusions on the way without anyone noticing.

**Its own part.** Finding the argument before the outline; a separate pass from the sources to the draft to find what was lost; one piece of work written for several readers.

**Beside published skills.** `technical-writing` is ahead on traceable claims. No published script checks every number of a text against its sources, so `in_source.py` was written here.

**In the folder.** `SKILL.md` (122 lines); references: `examples.md`, `tables.md`; scripts: `in_source.py`, `prose_check.py`; 1 invented case.

**Not for** daily updates, meeting minutes, slides or journal manuscripts.

**Tested.** In neither trial.

### `research-manuscript`

**The problem.** A manuscript only its authors can follow: results without the question they answer, numbers without a reading, a discussion that repeats the results.

**Its own part.** Reading the draft as an outsider; what belongs in the main text; rebuilding a section instead of polishing it.

**Beside published skills.** `nature-writing` with `nature-shared` decides what goes where and prepares a submission package, and is the one to use for journal format and the cover letter. The two complement each other.

**In the folder.** `SKILL.md` (97 lines); references: `before-and-after.md`; 1 invented case.

**Not for** deciding what the findings are, light edits to a settled text, proofs, response letters or journal formatting.

**Tested.** Trial of 24 December (two earlier tasks, skill named in the request, full instruction file loaded in both): 9.75 with the skill, 8.0 without, of 15 key points. `nature-writing` scored 8.5.

### `revise-existing-text`

**The problem.** A text with an owner and a stage (accepted, in proof, commented by a lead) that comes back changed more than was asked, with no way to see what changed.

**Its own part.** Finding out what one was invited to do; sorting what one sees before touching it; the smallest change that solves it; showing changes so that the owner can decide.

**Beside published skills.** No published skill starts from the owner and the stage. A published script that compares facts before and after an edit exists under a share-alike licence, so `kept_facts.py` was written here.

**In the folder.** `SKILL.md` (84 lines); references: `examples.md`; scripts: `apply_edits.py`, `kept_facts.py`; 1 invented case.

**Not for** a new text, rebuilding an argument or structure from the ground up, judging the science, removing AI-sounding style, or a response letter to reviewers.

**Tested.** In neither trial.
