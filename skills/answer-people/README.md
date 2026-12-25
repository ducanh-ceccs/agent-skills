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

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/answer-people ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/answer-people ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill. By name: `/answer-people` in Claude Code, `$answer-people` in Codex.

## An example

`examples/school-lunches/` is one invented case from end to end. The cook writes: "The list you sent on Monday says 140 lunches for the 12th. The calendar now says 164. I order the fish on Thursday morning. Which one is it?"

The first draft thanks her, explains two booking systems and asks whether she could order later. The message that goes out begins:

> 140 are certain, and up to 24 more may come: class 6A has not decided yet and has to tell us by Wednesday noon. I will write to you on Wednesday by two o'clock with the final number, so you have it before you order.

The note beside it says what Jo is committed to with that ("Somebody has to ask Mr Dahl at noon"), what was put in unasked (two nut allergies), and what was left out.

The checker on the first draft:

```
$ python3 scripts/check_message.py examples/school-lunches/first_draft.md --theirs examples/school-lunches/their_mail.txt
The reader cannot open this
  line 3: /srv/office/lunch/bookings_v3.csv
The reader has not used this name or code
  line 3: G6A
This binds the sender. True, and yours to say?
  line 3: [We will] We will let you know as soon as possible.
```

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about four pages |
| `examples/school-lunches/` | one case complete: mail, material, first draft, message, note for the sender |
| `references/examples.md` | six short cases, with a weak and a better reply |
| `templates/two-layers.md` | the note for the sender, and a table for several comments at once |
| `scripts/check_message.py` | places only you can open, files named without a link, sentences that bind you (English and Vietnamese), codes the reader has not used (`--theirs`), numbers that differ from what they were told before (`--sent`), and how long the message is when they asked for a few sentences |
| `scripts/test_check_message.py` | its tests |
| `evals/` | three exercises (two in Vietnamese, one in English), with a list of what a good answer does |

## What it needs

Python 3.9 or later, standard library only.

`humanizer` ([blader/humanizer](https://github.com/blader/humanizer)) goes well with it for the last pass over the wording. For a document, use `prose_check.py` of `research-report`: that one finds links whose target is missing on your disk, this one finds links whose target exists only there.

## Where it comes from, and how far it was tried

From one researcher's exchanges with an AI assistant about messages to a lead, colleagues, an editor and an administrator, over several months. The split into a part to send and a part for the sender is also found in `draft-response` (Anthropic, Apache-2.0); here it came from use, and no text was taken.

- **The checker on real drafts:** on four issue drafts about which somebody had asked whether they should link to internal files, it listed every file the drafts named without a usable link, among them the one that existed only on the writer's own machine.
- **A reply that got longer with the skill.** In a long trial with an invented project, a lead asked for "a few sentences" before a meeting. Both replies written with the skill were longer (227 and 189 words) than both without (140 and 155), with a table or a list, because several sentences here each invited one more thing. The text was changed and tried on another case, `bridge-monday`, three sessions each, two blind judgings: without the skill 6.0 to 6.5 of 7 points, with the old text 5.5 to 6.0, with the present one 6.0 to 7.0. The words went from about 150 to about 118; without the skill they were 94, and there the reader was not told that the limit is calculated and not measured.
- **The two older cases,** two sessions each with the old and the present text: no difference (4.0 to 4.5 of 5, 4.5 to 5.0 of 6). In three of the four hospital-beds replies the error still came before the number to plan with. One clause was added about that afterwards and has not been tried.
- **Not tried:** whether the recipients were better served. Nobody asked them.

## Adapting it

- Your own expressions of commitment: `--binding "we aim to"`, repeatable.
- A wiki or drive the reader has no access to: `--private wiki.example.org`.
- Forms of address, languages and who may promise what are your team's business. Put them into your own instructions.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
