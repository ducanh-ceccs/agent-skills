# agent-skills

Skills for research judgement and for recurring team documents. They work in Claude Code and Codex. Each skill stands alone and can be installed by itself. There is no fixed order and no skill that calls the others: a task may need one of them, several, or none.

| Skill | Use it for |
|---|---|
| `meeting-minutes` | Agendas, pre-meeting minutes, merging versions, post-meeting summaries |
| `findings-from-results` | Going from results to findings that hold up and that outsiders understand |
| `learn-from-literature` | Learning from papers how questions are asked, designs chosen and claims shown, and using that in your own study |
| `research-report` | Turning results, sources and notes into a report whose argument a reader can follow and use |
| `daily-report` | Short work updates from a day of sessions, logs or notes |
| `research-direction` | Finding, shaping and choosing research questions |
| `study-design` | Deciding what to compare, with which method, measure, baseline and runs, and when it is enough |
| `check-a-model` | Finding out whether a model, tool or pipeline does what you think, before running it at scale or reading meaning into it |
| `scientific-critique` | Judging a claim, result or plan, and responding when your own is questioned |
| `trace-a-difference` | Finding out why two results that should agree do not, and whether it matters |
| `figures-and-slides` | What a figure, diagram or deck should let people see |
| `explain-to-decide` | Explaining something so that the other person can judge it |
| `research-manuscript` | Writing, rebuilding or critically reading a journal manuscript so that an outsider can follow and believe it |
| `revise-existing-text` | Changing a text that has an owner and a stage, as far as invited and no further |
| `decode-transcript` | Turning a machine-made transcript, above all of mixed-language talk, into something minutes can be written from |
| `check-citations` | Whether cited sources exist, are the right ones and say what they are cited for; keeping a shared library in order |
| `rebuild-on-new-results` | Redoing figures, tables, slides and claims on a new version of the results so that old and new can be compared |
| `run-long-jobs` | Planning, starting, watching, stopping and handing over computing that runs for hours |
| `work-in-shared-files` | Reading and changing files that other people or other AI sessions also work on |
| `track-open-tasks` | What is still owed across meetings, chats and trackers, what comes first, and whether finished work is what was asked for |
| `docx-tables` | Readable tables in Word files, with a script to run after pandoc |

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

## Useful beside these

Skills by others that cover what is left out here. Install them from their own repositories.

| Skill | Use it for |
|---|---|
| [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp), `paper-search` | Finding, downloading and reading papers from many sources; `learn-from-literature` and `check-citations` begin where it ends |
| [YSLAB-ai/manuscript-writing](https://github.com/YSLAB-ai/manuscript-writing) | A checklist for precision and concision in a finished manuscript |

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
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-experiment` | Keeping the records of a run that could not be rebuilt later | `study-design` |
| [nimrodfisher/data-analytics-skills](https://github.com/nimrodfisher/data-analytics-skills), `recurring-report` | Reading the previous report and correcting what no longer holds | `daily-report` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-idea` | Developing the ideas a person already has; asking what each answer would change | `research-direction` |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep), `idea-creator` | Strong work nearby as a sign that a problem matters; not letting every option be the safe one | `research-direction` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `receiving-critical-review`, `requesting-red-team-review`, `investigating-anomalous-results` | Checking a comment before acting on it; showing a reviewer the material without the conclusion; listing every difference between two sides first | `scientific-critique`, `trace-a-difference` |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), `peer-review`, `scientific-critical-thinking`, `scientific-brainstorming` | The parts of a useful comment; comparing work with the alternatives and not with perfection; recording what would reopen a decision | `scientific-critique`, `study-design` |
| [obra/superpowers](https://github.com/obra/superpowers), `verification-before-completion` | Going through the request line by line before calling work done | `track-open-tasks` |
