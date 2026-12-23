# agent-skills

Private skills for recurring team documents and for research judgement. They work in Claude Code and Codex. Each skill stands alone and can be installed by itself.

| Skill | Use it for |
|---|---|
| `meeting-minutes` | Agendas, pre-meeting minutes, merging versions, post-meeting summaries |
| `findings-from-results` | Going from results to findings that hold up and that outsiders understand |

`meeting-minutes/references/team-profile.md` holds one team's conventions. Replace it when using the skill elsewhere.

## Install

Link a skill folder into the skills folder of the tool:

```bash
ln -s "$PWD/skills/meeting-minutes" ~/.claude/skills/meeting-minutes
ln -s "$PWD/skills/meeting-minutes" ~/.codex/skills/meeting-minutes
```

## What stays out of this repository

Project data, results, names, file IDs, paths and quotes from conversations. Test cases here are invented.

## Sources

The skills are written from the team's own experience. These published skills contributed ideas, restated in our own words. The parts used are under the MIT licence.

| Source | What it contributed | Used in |
|---|---|---|
| [daymade/claude-code-skills](https://github.com/daymade/claude-code-skills), `meeting-minutes-taker` | Recognising decisions by their elements, labelling speakers at the source, testing whether the notes answer later questions | `meeting-minutes` |
| [riekelt/technical-writer](https://github.com/riekelt/technical-writer), `writing-issues` | Stating the outcome of a task and who owns its open parts | `meeting-minutes` |
| [Light0305/Light-Science](https://github.com/Light0305/Light-Science), `light-analysis` | What an interval allows one to say, rival explanations, limits of repeated simulation | `findings-from-results` |
| [claesbackman/AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), `review-paper` | Choosing the main contribution, hedging errors in both directions | `findings-from-results` |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar), `results-analysis` | Matching the wording of a claim to its evidence | `findings-from-results` |
| [K-Dense-AI/science-superpowers](https://github.com/K-Dense-AI/science-superpowers), `investigating-anomalous-results` | Separating code error, data problem and real effect | `findings-from-results` |
| [brycewang-stanford/Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills), `02-forking-paths` | Checking robustness with choices that give ugly answers, without choices nobody would defend | `findings-from-results` |
