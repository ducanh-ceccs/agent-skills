# agent-skills

Skills for research judgement and for recurring team documents. They work in Claude Code and Codex. Each skill stands alone and can be installed by itself. There is no fixed order and no skill that calls the others: a task may need one of them, several, or none.

| Skill | Use it for |
|---|---|
| `meeting-minutes` | Agendas, pre-meeting minutes, merging versions, post-meeting summaries |
| `findings-from-results` | Looking through results to see what is going on, and going from there to findings that hold up and that outsiders understand |
| `learn-from-literature` | Learning from papers how questions are asked, designs chosen and claims shown, and using that in your own study |
| `research-report` | Turning results, sources and notes into a report whose argument a reader can follow and use |
| `daily-report` | Short work updates from a day of sessions, logs or notes |
| `research-direction` | Finding, shaping and choosing research questions |
| `study-design` | Deciding what to compare, with which method, measure, baseline and runs, and when it is enough |
| `check-a-model` | Finding out whether a model, tool or pipeline does what you think, before running it at scale or reading meaning into it |
| `scientific-critique` | Judging a claim, result or plan, and responding when your own is questioned |
| `build-on-past-work` | Making good use of work that already exists: finding what is known or decided, taking over something half done, handing it on |
| `trace-a-difference` | Finding out why two results that should agree do not, where a number came from, and what rests on something that changed. Includes a small script that records what a result was made from |
| `scientific-figures` | Using figures to find out what is in data, to check it, and to let others see a result, its cause and its uncertainty |
| `research-slides` | Turning research into a talk: the line of thought, what to leave out, titles, what is said, and changing a deck others have worked on |
| `answer-people` | Working out what someone needs when they write to you, and answering that |
| `learn-from-feedback` | Getting from a correction, a meeting or a repeated mistake to what should be done differently, with or without a new rule |
| `explain-clearly` | Explaining a method, figure or proposal so that the other person has it and can judge it or use it |
| `research-manuscript` | Writing, rebuilding or critically reading a journal manuscript so that an outsider can follow and believe it |
| `revise-existing-text` | Changing a text that has an owner and a stage, as far as invited and no further |

`meeting-minutes/references/team-profile.md` holds one team's conventions. Replace it when using the skill elsewhere.

## Install

Link the skill folders you want into the skills folder of the tool:

```bash
for s in skills/*/; do n=$(basename "$s"); ln -s "$PWD/skills/$n" ~/.claude/skills/$n; ln -s "$PWD/skills/$n" ~/.codex/skills/$n; done
```

### Check that the tool can see the descriptions

A skill is chosen by its description, and both tools may hide it.

- **Codex** lists skills by name only since version 0.176. To show descriptions again, set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart.
- **Claude Code** gives the whole list about 1 % of the context. When many skills are installed, those used least keep only their name. Switch off skills you do not use, or raise `skillListingBudgetFraction` in `~/.claude/settings.json`. `/context` shows the size of the list after trimming, and a start with `--debug` logs a warning when something was cut.

Naming the skill in the request works in either case.

## What stays out of this repository

Project data, results, names, file IDs, paths and quotes from conversations. Test cases here are invented.

## Sources

The skills are written from the team's own experience. These published skills contributed ideas, restated in our own words. The parts used are under the MIT licence unless the table says otherwise.

| Source | What it contributed | Used in |
|---|---|---|
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `meeting-minutes-taker` | Recognising decisions by their elements, labelling speakers at the source, testing whether the notes answer later questions | `meeting-minutes` |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer), `writing-issues` | Stating the outcome of a task and who owns its open parts | `meeting-minutes` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-analysis` | What an interval allows one to say, rival explanations, limits of repeated simulation | `findings-from-results` |
| [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills), `metric-movement-explainer` | Taking a total apart before cutting it by every column at hand | `findings-from-results` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `review-paper` | Choosing the main contribution, hedging errors in both directions | `findings-from-results` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar), `results-analysis` | Matching the wording of a claim to its evidence | `findings-from-results` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `investigating-anomalous-results` | Separating code error, data problem and real effect | `findings-from-results` |
| [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills), `02-forking-paths` | Checking robustness with choices that give ugly answers, without choices nobody would defend | `findings-from-results` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-design`, `light-idea` | Tying a comparison to a rival explanation; asking whether the conclusion would follow anyway from doing what a paper did | `learn-from-literature` |
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills), `nature-paper-xray`, `nature-paper-card` (Apache-2.0) | Reading a paper by what carries each claim | `learn-from-literature` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot), `build-evidence-map` | Sorting sources into support, against, limits and missing | `learn-from-literature`, `research-report` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar), `results-report` | What a figure has to do for a claim | `research-report` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep), `paper-claim-audit` | Checking a text against its sources in a separate pass, here turned around to find what is absent | `research-report` |
| [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills), `briefing-note` | Starting from the reader and their decision | `research-report` |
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
| [Gabberflast/academic-pptx-skill](https://github.com/Gabberflast/academic-pptx-skill) (idea only, licence unclear) | Reading the titles alone, in order, as the argument | `research-slides` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `explorable-deck` | Letting the idea choose the layout; linking the appendix from the place where a question comes up | `research-slides` |
| [pedrohcgs/claude-code-my-workflow](https://github.com/pedrohcgs/claude-code-my-workflow), `pedagogy-reviewer` | Going through a lecture as someone who has only what was shown before | `research-slides` |
