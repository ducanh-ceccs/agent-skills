# Where the ideas came from

The skills are written from one team's experience. The sources below contributed ideas, restated in our own words, with no sentence copied. Some skills name in their `README.md` the sources that matter most; for the others this table is the only record.

Three files go further than an idea and follow a published source closely: `research-direction/references/checking-earlier-work.md`, part B of `scientific-critique/templates/independent-review-brief.md`, and the way `scientific-figures/scripts/figure_check.py` runs a plotting script. Each names its source. The licence notices of those sources, and two shorter passages they also cover, are in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). The skill folders hold no copy of it or of the licence, so whoever passes on a single folder sends both files along.

The parts used are under the MIT licence unless the table says otherwise. The licence of each source was read in its licence file, except where a row says how it is known. "Idea only" marks a source with no licence, or with one that does not fit this repository.

Skills and programs that ours call, and that are not restated here, stand in [companions.json](../companions.json).

## Published skills and tools

| Source | What it contributed | Used in |
|---|---|---|
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `meeting-minutes-taker` | Recognising decisions by their elements, labelling speakers at the source, testing whether the notes answer later questions | `meeting-minutes` |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer), `writing-issues` | Stating the outcome of a task and who owns its open parts | `meeting-minutes` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-analysis` | What an interval allows one to say, rival explanations, limits of repeated simulation; numerical error before a small difference; "not assessed yet" as a state of its own | `findings-from-results`, `study-design` |
| [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills), `metric-movement-explainer` | Taking a total apart before cutting it by every column at hand | `findings-from-results` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `review-paper` | Choosing the main contribution, hedging errors in both directions | `findings-from-results` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar), `results-analysis` | Matching the wording of a claim to its evidence | `findings-from-results` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `investigating-anomalous-results` | Separating code error, data problem and real effect | `findings-from-results` |
| [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills), `02-forking-paths` (from [brycewang-stanford/p-hacking-skills](https://github.com/brycewang-stanford/p-hacking-skills), MIT. The collection that re-publishes it is CC BY-SA 4.0) | Checking robustness with choices that give ugly answers, without choices nobody would defend | `findings-from-results` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-design`, `light-idea` | Tying a comparison to a rival explanation; asking whether the conclusion would follow anyway from doing what a paper did | `learn-from-literature` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-paper-xray`, `nature-paper-card` (Apache-2.0) | Reading a paper by what carries each claim | `learn-from-literature` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot), `build-evidence-map` | Sorting sources into support, against, limits and missing | `learn-from-literature`, `research-report` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar), `results-report` | What a figure has to do for a claim | `research-report` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep), `paper-claim-audit` | Checking a text against its sources in a separate pass, here turned around to find what is absent | `research-report` |
| [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills), `briefing-note` (idea only. From [charlescoverdale/econstack](https://github.com/charlescoverdale/econstack), MIT by its README, no licence file. The collection that re-publishes it is CC BY-SA 4.0) | Starting from the reader and their decision | `research-report` |
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `continue-claude-code-work` | Checking what a broken-off session claims against what is on disk | `build-on-past-work` |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer), `documenting-legacy-codebases` | Leaving a choice nobody can explain marked as open | `build-on-past-work` |
| [mattpocock/skills](https://github.com/mattpocock/skills), `handoff` | Pointing to what exists instead of copying it into a handover | `build-on-past-work` |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), `draft-response` (Apache-2.0) | Keeping the notes for the sender apart from the message, and looking for commitments that are not the sender's to make | `answer-people` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot), `pr-address-feedback` | Deciding for each comment whether to act or to reply, and taking comments of one kind together | `answer-people` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-response` (Apache-2.0) | A misunderstanding may have been caused by the text itself | `answer-people` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `voice-builder` | "No new rule" as a valid result; asking whether an existing rule was loaded before writing another | `learn-from-feedback` |
| [mattpocock/skills](https://github.com/mattpocock/skills), `retro` | Preferring a check to a written rule, and asking which old rule can go | `learn-from-feedback` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-experiment` | Keeping the records of a run that could not be rebuilt later | `study-design` |
| [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills), `recurring-report` | Reading the previous report and correcting what no longer holds | `daily-report` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-idea` | Developing the ideas a person already has; asking what each answer would change | `research-direction` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep), `idea-creator` | Strong work nearby as a sign that a problem matters; not letting every option be the safe one | `research-direction` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `receiving-critical-review`, `requesting-red-team-review`, `investigating-anomalous-results` | Checking a comment before acting on it; showing a reviewer the material without the conclusion; listing every difference between two sides first | `scientific-critique`, `trace-a-difference` |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), `peer-review`, `scientific-critical-thinking`, `scientific-brainstorming` | The parts of a useful comment; comparing work with the alternatives and not with perfection; recording what would reopen a decision | `scientific-critique`, `study-design` |
| [SNL-UCSB/data-visualization-skill](https://github.com/SNL-UCSB/data-visualization-skill) | Drawing to see and not to present; asking after each plot what is odd; taking out the dominant pattern to see what is left | `scientific-figures` |
| [JLSteenwyk/iris](https://github.com/JLSteenwyk/iris), `integrate-evidence` | Drawing the condition under which two explanations differ; noting what has to stay before changing a figure | `scientific-figures` |
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `data-visualization-discipline` | Two lines share a frame when one sentence explains why each is high or low | `scientific-figures` |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer), `diagramming-processes` | An arrow is a claim, and a short straight sequence is better as a list | `scientific-figures` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-figure`, `nature-paper2ppt` (Apache-2.0) | Each panel has a job of its own; after changing a slide, following what refers to it | `scientific-figures`, `research-slides` |
| [Gabberflast/academic-pptx-skill](https://github.com/Gabberflast/academic-pptx-skill) (MIT) | Reading the titles alone, in order, as the argument | `research-slides` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `explorable-deck` | Letting the idea choose the layout; linking the appendix from the place where a question comes up | `research-slides` |
| [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow), `pedagogy-reviewer` | Going through a lecture as someone who has only what was shown before | `research-slides` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-design` | Looking for the comparison in which rival explanations part | `study-design` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-idea` | A question whose every outcome counts as success is not ready; searching again after the idea has changed | `research-direction` |
| [skthewimp/karthik-data-visualization-skill](https://github.com/skthewimp/karthik-data-visualization-skill), `exploratory-notebook`, `model-diagnosis`, `dataviz-precision` | Letting each plot choose the next; saying beforehand which errors should shrink; digits set by the spread of the values | `scientific-figures`, `check-a-model` |
| [SNL-UCSB/data-visualization-skill](https://github.com/SNL-UCSB/data-visualization-skill), presentation gate | Checking the figure and its fonts in the file the reader gets | `scientific-figures` |
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `data-visualization-discipline` | Unknown cases in the denominator; a last period that is not over | `scientific-figures` |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), `simpy` | A separate random stream for each source of chance | `check-a-model` |
| [Gabberflast/academic-pptx-skill](https://github.com/Gabberflast/academic-pptx-skill) (MIT) | Covering the title, then the figure; marking slides to skip | `research-slides` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `explorable-beamer` | Asking the room for a guess before the answer | `research-slides` |
| [tristanmanchester/agent-skills](https://github.com/tristanmanchester/agent-skills), `giving-presentations` (no licence found, idea only) | The worry behind a likely question | `research-slides` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-shared` (Apache-2.0) | Placing a check by what it does to the reading; looking for what can go before adding a sentence | `research-manuscript` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-paper-xray` (Apache-2.0) | Reading the appendix for what the text leaves out | `learn-from-literature` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar), `doc-coauthoring` | Trying the text on a fresh reader who has only the document | `research-report` |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer), `writing-design-docs` | Giving each rejected option its best argument | `research-report` |
| [wshobson/agents](https://github.com/wshobson/agents), `forecast-audit` | Comparing only the cases both sides have | `trace-a-difference` |
| [mattpocock/skills](https://github.com/mattpocock/skills), `retro`, `diagnosing-bugs` | A check that exists and was never connected; shrinking a run to the smallest one that still differs | `learn-from-feedback`, `trace-a-difference` |
| [obra/superpowers](https://github.com/obra/superpowers), `writing-skills` | Watching the fault happen without the new rule first | `learn-from-feedback` |
| [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills), `explain-methodology` | Beginning with the choice that moves the result most | `explain-clearly` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-design` | A written plan with a rival for each claim, outcomes that support, refute or cannot decide, and where rivals predict the same | `study-design/templates/design-note.md` |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), `hypothesis-generation` | Columns of the table of rival explanations, with a result that would count against each | `study-design/templates/design-note.md` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `requesting-red-team-review` | A fixed brief for attacking a stated claim, with what to send back. Part B is adapted closely, see THIRD_PARTY_NOTICES.md | `scientific-critique/templates/independent-review-brief.md` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-idea` | Several routes for searching earlier work, bounded states of a search, a card for an idea set aside. Adapted closely, see THIRD_PARTY_NOTICES.md | `research-direction/references/checking-earlier-work.md` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-analysis` | Numerical error by kind, what an interval covers, a tally of planned against actual runs | `findings-from-results/references/what-the-calculation-leaves-open.md` |
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `continue-claude-code-work` | A short block to fill before changing anything when a session is resumed, most of its fields from that skill, see THIRD_PARTY_NOTICES.md | `build-on-past-work` |
| [mattpocock/skills](https://github.com/mattpocock/skills), `diagnosing-bugs`, `handoff` | Keeping one command that shows the fault on the smallest case; marking what was only assumed in a handover | `trace-a-difference`, `build-on-past-work` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `investigating-anomalous-results` | Counting at each hand-over from raw data to result | `trace-a-difference` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot), `poka-yoke` | Grading a remedy from making the mistake impossible down to asking for care | `learn-from-feedback` |
| [SNL-UCSB/data-visualization-skill](https://github.com/SNL-UCSB/data-visualization-skill) | How a skill is documented for someone deciding whether to adopt it; a hand-over that says what was opened and what it showed | the documents of this repository, the hand-over sections of four skills |
| [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills), `de-AIGC-skills` (CC BY-SA 4.0, idea only) | Comparing the numbers, citations and negations of a text before and after an edit. The script here was written from the behaviour wanted, with scanners and word lists of its own | `revise-existing-text/scripts/kept_facts.py` |
| [obra/superpowers](https://github.com/obra/superpowers), `verification-before-completion` | Evidence for "done" is made now and not remembered; a helper's report of success is a claim to check | `carry-work-through` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot), `receipts`, `intent-drift` | Grades of evidence behind "done"; what was not named is not thereby out of scope | `carry-work-through` |
| [wshobson/agents](https://github.com/wshobson/agents), `session-guard` | What exists only in the conversation is lost when it is summarised | `carry-work-through` |
| [obra/superpowers](https://github.com/obra/superpowers), `executing-plans` | Working from the files and not from recollection | `carry-work-through` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-memory` | A recorded decision carries its reason and what would reopen it | `carry-work-through` |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), `status-report` (Apache-2.0) | A decision that is needed comes with a recommendation | `carry-work-through` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep), `experiment-queue`, `monitor-experiment` | Judging completion by the output that should exist; looking less often while a batch is healthy | `run-a-batch` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot), `batch-script-progress` | Giving no estimate of the time left that was not measured | `run-a-batch` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-experiment` | Submitted is not finished | `run-a-batch` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-paper-card` (Apache-2.0) | Saying where each line of a note comes from and how to find it again; contradictions inside one paper | `learn-from-literature/references/notes-and-review-record.md` |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), `literature-review` | Search strings with their dates; records against reports against studies; reports that could not be obtained | `learn-from-literature/references/notes-and-review-record.md` |
| [cailmdaley/skills](https://github.com/cailmdaley/skills), `constitution` (Apache-2.0) | Writing how to see what is left, and not a count that goes stale | `carry-work-through` |
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `docs-cleaner` | Asking whether a fact can be looked up where it is defined | `keep-project-knowledge` |
| [WUBING2023/PaperSpine](https://github.com/WUBING2023/PaperSpine), `figure_layout_probe.py` | Running a plotting script without its own output, and comparing text boxes. See THIRD_PARTY_NOTICES.md | `scientific-figures/scripts/figure_check.py` |
| [EvoSkills](https://github.com/EvoScientist/EvoSkills), `academic-slides` (Apache-2.0) | Three rehearsals with different jobs | `stand-behind-your-work` |
| [mattpocock/skills](https://github.com/mattpocock/skills), `grilling` | One question after another, each following from the last answer | `stand-behind-your-work` |
| [obra/superpowers](https://github.com/obra/superpowers), `writing-skills` | Letting the kind of failure decide the form of the guidance | `docs/design.md` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep), `paper-claim-audit` | A reader who gets only the text and the raw files, and what to ask of each number. Without its second provider | `research-report` |
| [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow), `challenge` | Writing the other choices down before seeing results; keeping apart those that change what is estimated | `findings-from-results` |
| [transferwise/wise-pizza](https://github.com/transferwise/wise-pizza) (Apache-2.0) | Letting every direction compete for where a change sits. The lines here are our own and add what chance alone would reach | `findings-from-results/references/exploring.md` |
| [DeclareDesign](https://declaredesign.org) (MIT) | Simulating a whole design with no effect in it | `study-design` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `preregistering-analysis` | Showing from git that the note came before the result. The lines are our own and allow additions at the end | `study-design/templates/design-note.md` |

## Papers, books and guides

| Source | What it contributed | Used in |
|---|---|---|
| Anthropic, "Effective harnesses for long-running agents" (2025) and "Harness design for long-running application development" (2026) | Parts with a condition written before the work, one place for progress, looking at the state before going on | `carry-work-through` |
| Michael Nygard on decision records, and [MADR](https://adr.github.io/madr/) | Keeping the reason and the rejected options with a decision | `keep-project-knowledge` |
| Andy Matuschak on evergreen notes; *Software Engineering at Google*, chapter 10 | One idea to a note, titled as a statement; one canonical page | `keep-project-knowledge` |
| The literature on measurement named at the end of `study-design/references/a-measure-of-your-own.md` | How a measure is shown to be sound, and how it fails | `study-design` |
| Simon Peyton Jones on research talks, Jonathan Shewchuk on academic talks, Naegle's ten simple rules for slides | How much motivation a talk can carry, coming back to the question | `research-slides` |
| Two openly published guides named in `scientific-critique/references/going-through-a-whole-piece.md` | Going through a whole piece so that the reader sees what was looked at | `scientific-critique` |
| Roediger and Karpicke (2006), Rozenblit and Keil (2002), abstracts | What testing oneself does and does not do; people overrate how well they understand how a thing works | `stand-behind-your-work` |
