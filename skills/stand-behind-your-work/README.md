# stand-behind-your-work

For the evening before you present work and get questioned on it, when part of that work was made by an assistant, a colleague or a tool.

## What it solves

The page reads well and every number on it can be traced. Then somebody asks "what exactly is in that number?" and three different answers come out. A strong assistant left to itself writes a good talk, finds the errors in the material and lists the likely questions with answers. What it leaves out is you: nobody finds out what you can say in your own words until the room does.

What changes when it is used: the assistant reads the material, and then asks you before it tells you anything, one question at a time, as your listener would. Where you are vague it asks once more, shows the place in the source, and comes back later to hear you say it. It stops when the few things that matter hold. After that come the sheet for the hour, the agreement with whoever presents beside you, and on the same day the list of what stayed open and what was said wrong.

## When to use it, and when not

- "Prepare me for tomorrow", "what will they ask?", "I have to present what Kim did."
- A defence, a hearing, a committee, a project review.
- After a meeting: "I think I said something wrong."

A routine check-in needs none of this, and neither does an hour with people who come to think along.

| You want to | Better |
|---|---|
| build or rework the slides | `research-slides` |
| write the agenda or the minutes | `meeting-minutes` |
| understand a method from the ground up | `explain-clearly`, or [`teach` of mattpocock/skills](https://github.com/mattpocock/skills) (MIT) over several sessions |
| know whether the result itself holds | `scientific-critique` |
| settle an open design by being questioned | [`grilling` of mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| advice on voice, posture and the day itself | `academic-slides` in [EvoSkills](https://github.com/EvoScientist/EvoSkills) (Apache-2.0), `delivery-and-qa.md` |

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s stand-behind-your-work -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests like the ones above. It needs you in the conversation. By name: `/stand-behind-your-work` in Claude Code, `$stand-behind-your-work` in Codex.

**Needs:** nothing. Two lines of `awk` count the words.

**Uses when they are there:** `thesis-viva` (questions for the defence of a thesis). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## An example

`examples/repair-cafe/` is one invented case with every step as a file. Nadia speaks before a town committee, with a page that says "we kept 917 kg out of the waste". From the rehearsal:

> **Assistant:** 917 kilos. How did you get that?
> **Nadia:** We weighed the things. Well, Tom did that part. It is what we kept out of the bin.
> **Assistant:** Which things are in it?
> **Nadia:** All of them. The 264.
> **Assistant:** Also a radio that went home broken?
> **Nadia:** Oh.

Nothing had been weighed, and what stayed broken was counted in. The page now says about 630 kg, and Nadia can say what that is.

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about four pages |
| `examples/repair-cafe/` | the material, four lines before and after, the rehearsal, the sheet, the note of the same evening with a correction to send |
| `templates/four-lines.md` | for each thing that will be seen: what was done, what others do, why this way, what is not known |
| `templates/run-sheet.md` | the hour step by step, "if asked" beside the step, what not to say, and the few lines for the same day |
| `evals/watering-bags/` | an exercise in Vietnamese to be held as a conversation with a presenter who is vague on three things; its first message starts it, and you or a second session play the presenter |

Two lines of `awk` in `SKILL.md` count the words of each step against its minutes. They cannot tell whether the words are worth saying. Nothing has to be installed.

## Where it comes from, and how far it was tried

From the meetings of one research team between April and December 2026: what was asked in them, what nobody could answer, the scripts written beforehand and the corrections found afterwards. In one of them, about ten sentences of one presenter needed a correction or an addition when somebody held them against the code and the results. Among them were a plan told as if it had been carried out, a colleague's method told as one's own, an "all" that was a "most", and a "yes" to a wrong summary. In four meetings we could hold the script against the recording, and almost none of its wording came back.

The idea of three rehearsals with different jobs is in `academic-slides` of EvoSkills (Apache-2.0), that of questions one after the other in `grilling` of mattpocock/skills (MIT). No text was taken. `grilling` puts a recommended answer under each question, because it settles decisions. Here the answer is held back, because the point is to hear the other person. Of the two studies named in `SKILL.md` we read the abstracts only.

- **Held as a conversation, with and without the skill.** In `evals/watering-bags`, a script plays a presenter who is vague on three things the material explains. Nine conversations with one strong model, six with the skill. **On paper there was no difference:** all nine found the three faults of the page and wrote a talk, answers and a corrected page. **With the person there was:** with the skill, 17 of the 18 weak spots were put to the presenter before the answer was given, without it none of 9. In the last four conversations, after repairs to the script and small changes to the text, the presenter ended up saying 10 of the 12 in their own words. The narrower second question came on the first weak spot only, and one run went over to writing without saying why it stopped asking. We scored this ourselves.
- **Foreseeing questions, one real meeting.** From the agenda, four sessions listed 20 questions each, two with the section "Where questions come from" and two on a plain request. Held against the 18 questions really asked, a third of them about people, tools and versions, the plain lists touched 5 and 6, the others 8 and 7. A close match was rare: none in the plain lists, one in each of the others. One meeting, scored by us, so read it as a hint.
- **Words against minutes, on two real scripts.** For one of 23 steps, the start times worked out from the words were within half a minute of those its author had set. The other turned out to hold 8 to 11 minutes of speech. The Vietnamese range comes from the captions of two recorded meetings; the English one is a convention we did not measure.
- **Not tried:** a real person preparing a real talk with it. Whether they then answer better in the room, nobody knows yet. Count next time how many questions got an answer on the spot and how many statements had to be corrected afterwards.

## Adapting it

- Your own speed, or another language: say one step aloud with a clock and put your words per minute in place of 150 and 110 in the command. It counts words between spaces, so it does not work for languages written without them.
- A group with fixed rules for its reviews (who speaks, what must be shown) puts them into its own instructions, and they win over this page.
- How hard the questioning is, you say in the first message: "go easy" and "be the toughest member of the panel" are both fine.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
