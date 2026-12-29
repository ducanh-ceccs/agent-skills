# answer-people

For the moment when somebody has written to you and you, or your assistant, have to answer: a colleague, a lead, a client, a reviewer, somebody on a ticket.

## What it solves

A reply can be right in every sentence and still make the other person write again. Usually it answered the words and not the need, or it stood in place of work that should have been done, or it carried the sender's own worries. Assistants add a fault of their own: a file path that opens only on your machine, and a promise you never made.

What changes when it is used: first the question of what they will do with the answer, then whether this is something to answer, to do or to ask back, and only then the text. The user gets two things kept apart: a message that can be sent as it stands, and a note with what the sender has to know.

## When to use it, and when not

- "What does she want?", "Do I have to do anything?", "Draft a reply."
- Several comments have come back at once and each needs something different.
- An issue, a ticket or a row in a shared table is about to be read by others.

| You want to | Better |
|---|---|
| understand something yourself, or have it explained | `explain-clearly` |
| find out whether a criticism is right | `scientific-critique` |
| apply comments to a text | `revise-existing-text` |
| answer reviewers of a paper point by point | a response-letter skill such as `nature-response` |
| sort a whole mailbox | `inbox-manager` in Anthropic's [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) |
| write to customers in a house style | `draft-response` in the same collection |

It writes drafts. It never sends anything.

The line to `explain-clearly`: there the other person is in the conversation and can say "I don't follow". Here they are absent, somebody's word is given, and the product is a message that leaves the house. When you have to understand a matter before you can reply, use one after the other.

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s answer-people -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

Give it the messages you got, not only your summary of them. By name: `/answer-people` in Claude Code, `$answer-people` in Codex.

**Needs:** nothing but `grep` and `comm`, which every Linux and macOS has.

**Uses when they are there:** `nature-response` for the whole reply to the reviewers of a paper. [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## An example

`examples/school-lunches/` is one invented case from end to end. The cook writes: "The list you sent on Monday says 140 lunches for the 12th. The calendar now says 164. I order the fish on Thursday morning. Which one is it?"

The first draft thanks her, explains two booking systems and asks whether she could order later. The message that goes out begins:

> 140 are certain, and up to 24 more may come: class 6A has not decided yet and has to tell us by Wednesday noon. I will write to you on Wednesday by two o'clock with the final number, so you have it before you order.

The note beside it says what Jo is committed to with that ("Somebody has to ask Mr Dahl at noon"), what was put in unasked (two nut allergies), and what was left out.

Two searches on the first draft show the path that only the sender can open, and a code the reader never used (the commands stand in `SKILL.md`):

```
3: ... /srv/office/lunch/bookings_v3.csv ...
G6A
```

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about four pages |
| `examples/school-lunches/` | one case complete: mail, material, first draft, message, note for the sender |
| `references/examples.md` | six short cases, with a weak and a better reply |
| `templates/two-layers.md` | the note for the sender, and a table for several comments at once |
| `evals/` | three exercises (two in Vietnamese, one in English), with a list of what a good answer does |

## Where it comes from, and how far it was tested

From one researcher's exchanges with an AI assistant about messages to a lead, colleagues, an editor and an administrator, over several months. The split into a part to send and a part for the sender is also found in `draft-response` (Anthropic, Apache-2.0); here it came from use, and no text was taken.

- **Replies got longer with it, and that was repaired.** Asked for "a few sentences", both replies with an earlier text were longer (227 and 189 words) than both without (140 and 155), because several sentences each invited one more thing. On another case, three sessions each, two blind markings: without the skill 6.0 to 6.5 of 7 points in 94 words, with the old text 5.5 to 6.0 in 150, with the present one 6.0 to 7.0 in 118. What the shorter replies left out was that the limit is calculated and not measured.
- **On two other cases** the old and the present text came out level.
- **Two of its worked cases taught a mistake** until 29 December 2026: a margin of error for people who had chosen to reply, and roadworks said to be without effect on other lines. An outside reading found both.
- **Not tried:** whether the recipients were better served. Nobody asked them.

## Adapting it

- A wiki or drive the reader has no access to: add its address to the first search.
- Forms of address, languages and who may promise what are your team's business. Put them into your own instructions.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
