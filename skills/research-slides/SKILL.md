---
name: research-slides
description: Build or rework a research talk, its storyline, order, titles, what is cut, shown or said. For a check-in, results talk, conference, defence or class, slides that feel disconnected or like a report, "is this slide needed?", a script, or a deck others worked on. Not for one figure.
---

# Research slides

A talk gives people one pass, in your order, at your speed. They cannot turn back a page, and they do not know what you know. Decks about research usually fail in one of two ways. Either the report is cut into pages, with its tables, codes and caveats, and nobody can say what the point was. Or the deck is made smooth, with a template, short bullets and a tidy number of slides, and the reasoning, the conditions and the parts the group had already agreed on are gone.

Four questions carry most of the work. What do the listeners know by now? What does this slide add? Where will they need it later? What would be lost without it? When you can answer them for every slide, there is a talk, and layout is a smaller matter.

Changing one slide needs only a look at its two neighbours. House style, templates and checks in the user's own environment go first.

What comes with this file, each named again where it helps:

- `templates/storyline.md`, one line for each slide, empty and filled in
- `references/sample-deck.md`, one invented study as a first draft and reworked, with the reason for each change; look at `assets/sample-deck/draft.png` and `assets/sample-deck/reworked.png` first
- `references/examples.md`, short cases of advice and deck changes that went wrong, and what was better
- `scripts/decks.py`, for .pptx: the titles in order, or what changed between two versions
- `references/team-profile.md`, the conventions of one team, to be replaced with yours
- `references/for-a-class.md`, when the talk is a lesson

These paths start at the folder that holds this file, not at the folder you are working in. Run the script as `uv run <that folder>/scripts/decks.py`, which fetches the library python-pptx the first time, or with `python3` when that is installed.

This page decides what the talk says. For the file itself open the skill that handles it: `pptx` for .pptx (build, edit, check that it opens), and for a single figure `scientific-figures` or a plotting skill. For a talk in LaTeX Beamer, `econ-slides` (also outside economics) has better tools than the two scripts here. Where the fixed frame of another skill, such as a set order of sections or a last slide of a certain kind, differs from what this room needs, the room decides.

## What is the meeting for?

The same work makes different decks, because people leave with different things.

| Occasion | They should leave able to | What tends to spoil it |
|---|---|---|
| Regular check-in with a lead | discuss what is new and clear what is in the way | starting from the beginning again, old slides redrawn |
| Meeting that decides | choose, knowing the gain, the price and what is not known yet | the request appearing only at the end, a condition said once and forgotten by the time they vote |
| Results talk | believe a few findings and see why they come out so | run status, internal names, every result at equal volume |
| Conference | remember one idea and how far it holds | abbreviations, several messages, no word on limits |
| Class | do something they could not do before | cards, definitions and sources, and nothing to try |

A real occasion often mixes them. If you do not know who is coming, how long there is, or whether the deck will be read later without a speaker, ask, or choose and say what you chose. People who are there to decide should hear in the first minutes what they are asked, and see the condition again beside the request. An internal deck may show work in progress, choices with their reasons, and doubts, with a date on them. In the other rooms these are noise.

At a check-in, new results and what blocks the work come first. Not every point needs a decision. The framing an outside room needs can be skipped with people who have heard it. What the lead asked for last time should be easy to find, since that is what they look for. Slides they have seen pass quickly, with a stop where something changed.

## Find the line of thought first

Write it in sentences, one for each step, before touching slides. Each sentence should need the one before it. For a long or important deck, agree on this text first. It is much cheaper to argue about than thirty slides, and the order stays in the hands of the person who will stand in front. `templates/storyline.md` gives it a form: after this slide they also know that..., and which later slide needs it.

Once the deck exists, copy out all titles and read them as one paragraph. Where the reading stumbles, the argument usually stumbles as well: two slides say the same thing, one belongs earlier, one serves nothing that follows. Merge, move or drop. Rewording the title comes last, because it can hide the break. Reading slide by slide will not show this, however careful the check.

Say the talk aloud, too. If you have to invent a sentence to get from one slide to the next, the two are not connected yet.

A chain has a weakness: whoever misses one link has lost the rest, and in a long talk everyone misses one. So come back to the question. After each finding, one sentence on what stands now and what is still open lets people get on again.

An agreed plan is a direction. If the results turn out differently, change the story and say so. The question slide, the outline and the conclusion were written for the old results, so look whether every question still gets an answer and every finding still answers one.

## What do they know by now?

You know how it ends, so you will not notice what is missing. Go through the deck as someone who has only the slides before this one. Is every name, index, group and place on this slide known already? Does it explain something nobody has seen happen?

You may open with a question, a guess or even the conclusion, as long as it can be understood from what is there. What does not work is leaning on a result that has not been shown. "As we will see later" does not repair that. Move the slide, or give people what they need on the spot. And do not teach again what the last slide taught.

People who are new to the subject usually need the system first, then what happens, then why. The system is the thing in the world, who does what, with what and from where. The list of data sets and model parts means little until people can picture that. (A room of modellers may want it the other way round.)

A finding surprises only those who had an expectation, so let them form one. Two or three things they know or accept, each leading to the next, then what one would guess from them, then what was found, also when it went against the guess. In a talk you can ask the room for the guess before you show the answer. When the interesting part is a difference, show both sides before the difference.

When the argument turns on a distinction the room may not know, two kinds of service, two treatments, the names will not carry it. Put the two side by side in the same frame: what each is, what it costs, when it is used, with a picture of the difference itself. A term that comes up once needs half a sentence and no slide. And explained once is not remembered. After a slide of seven abbreviations nobody can follow the fifth, so write the word out, or let the same colour, number or small picture come back with it.

## Why the study, and how much of it to show

Background does two jobs, and they belong in different places. Some of it explains one result and goes beside that result (next section). Some of it says why the study exists, and that part comes before the design, because the room judges the design by it.

How much of the second kind is needed depends on who is there.

- *They asked for the work, or saw it last week.* A sentence, or nothing.
- *They know the field and judge whether this is worth doing or new*, as a lead looking at a design does, or a committee. A chain they could repeat: named earlier studies and what they found, the gap these share, what this study adds, what would change if it holds. It can be short.
- *They come from outside and do not see a problem yet.* The problem itself, in one concrete case, before any literature. Earlier work is credited where you use it. This can take several slides, as long as each answers the question the one before it raises.

A list of prior work loses all three rooms, and so do three lists (literature, gaps, contributions) and general words about the field.

To test a background slide, take it out and read its two neighbours aloud. If a listener would now ask something ("why would a storm change the running costs?"), that question is the slide's job. Keep it, let the title answer the question, and cut what does not help to answer it. It is a step of the argument and should not be dressed as a finding. If nobody would ask anything, it can go. Evidence from elsewhere that the trouble is real earns its room in the same way, when these listeners doubt it.

Openings grow, because every round adds a slide and none leaves. Count what comes before the first result, separately for the reason of the study and for how it was done, and ask of each slide whether this room would miss it.

A result borrowed from someone stands with the name right beside it, "Okafor 2021: a third of visits". The full reference can stand small at the foot or on the last slide. A row of names at the foot, tied to nothing above, does not tell who found what, and what you made yourself needs no source line.

When a study has parts defined against each other, a baseline and what is added to it, say what both are before showing results of either, since the first results will be read as half of a comparison. When the second part was designed because of what the first one showed, the other order tells it better: the result, the question it raised, the second part.

## Give a result its surroundings

A result with nothing beside it draws the question "so what?". Put next to it the piece of context that explains it, on the same slide or the one before. It can be the very picture they saw at the start: unchanged and smaller, it is recognised at once, while a new drawing of it has to be read anew. An overview at the start of a long deck does not do that, since nobody remembers which part of it matters here. Say why the numbers differ, and what follows for the question of the talk. And tell people what counts as large: four minutes says nothing to a room that does not know whether two is good.

If you do not know why, do not write a guess on the slide. Look whether the data can tell, and otherwise tell the person you work for that it is open.

## Choose

Everything shown at the same volume means nothing stands out. Pick the few findings you would yourself call important, give each the room it needs, often several slides to lay it out, take it apart and explain it, and bring the best one early enough to be heard. The rest goes to an appendix, linked from the place where the question will come up.

A number of slides is a ceiling that forces the choice. It is not a quota to fill, and it is no reason to throw out work that people have settled.

Before adding a slide, finish this sentence: "after it, they also know that ...". If you cannot, it replaces an existing slide or it is not needed. The same numbers in another chart are the same result. When someone says there is nothing new or that it is not insightful, find out which of two things is missing. The view may hide what is in the data; then go back to the single cases and draw those. Or there is no finding yet; then look for the question a listener would still have, and for a comparison that answers it with the data at hand. If there is none by this afternoon, say so, and go deeper into one result you already have.

A deck in which you collect every result so as to see what the finding is, or several versions of a figure side by side, is a workbench. Keep it apart, and take into the talk only what was chosen from it.

## Titles

A title says what can be understood, and in which direction: "Evening trains recover their delay, morning trains pass it on". A topic, "Delay analysis", leaves the work to the listener. So does a bare number, "Delay 4 to 11 minutes on 23 lines". The number belongs there when it makes the claim easier to believe or is itself the surprise. Take the number out and see whether an idea is left. Then cover the title: does the figure still show it? Cover the figure: if nothing is missed, the figure is not doing its work.

Keep it short. In a long deck people also need to know where they are, and a small label or a phrase that recurs will do. Let the marks follow the argument. Bending the argument to fit three research questions or a fixed frame shows.

## On the slide, or said?

The step of the argument stands on the slide, in few words. If the presenter says the most important sentence and the slide does not have it, those who look later will miss it. What only helps when someone asks goes to the notes: settings, checks, sample sizes that do not change the reading, mapping to other studies. A wall of text loses people just as surely, also when it has been turned into a dense table.

For a comparison, people need what was changed and what was kept. The full table of settings is for the team or the appendix. In a table that serves a decision, bring out the rows where there is a real choice and mute those that are the same in every case (a table for looking things up keeps them all). Not every slide needs a picture. But when the presenter needs minutes of talking for something others have drawn, a machine, a kind of curve, the picture is missing.

Let the layout follow what the slide has to do. A contrast wants two halves with the same frame, a process wants an order, a single striking number wants space. Split a slide when people must understand A before they can look at B, or when the text gets small. Keep things together when they mean something only side by side. One layout for everything makes different ideas look alike.

A slide speaks to the room, also when it exists because someone asked for it. "Motivation from the meeting", a slide on what this version adds to the last one, or wording that answers the person who commented tell the story of the revision and not of the research.

## Limits

Hedges sprinkled over a deck cost trust and explain nothing. Hiding something that changes the conclusion is worse. In this order:

1. Can it be settled now, with data you have?
2. Is the claim too wide? Narrow it, and often no hedge is needed.
3. Would showing something else avoid the misreading? If amounts will be taken for real prices, show the ranking.
4. Does it still change how the result is read? Say it in a few concrete words beside the result: "plots near the river are also larger".

General modesty, such as "preliminary" or "to be interpreted with care", can go. A conference talk often gains from one place that says what the work does and does not show. Whatever you take off a slide, tell the presenter, who will be asked about it.

## The spoken part

Write speech. One main point for each slide, what the picture does not say by itself, one number and the rest rounded. It should not reread the slide, answer objections nobody raised, or mention who asked for what. If the presenter also has to learn how a figure was made, put that under the spoken text as a separate part. When a slide changes, its text changes with it.

The script puts words into the presenter's mouth, so every "we" in it has to be true of them. If the notes say the lead talked with outside experts, the presenter did not.

When the deck is longer than the time, mark which slides will be shown and which go first if time runs out, so that the main result and its limits are not what gets rushed. In the notes of each slide goes the one question it is likely to raise, with its answer. A full script and a list of answers do not show whether the presenter can explain the work. Asking them does.

A script that sounds natural from one slide to the next is the best sign that the story holds.

## Changing a deck that is alive

A deck that has gone through many rounds holds decisions that are written nowhere. Before changing a part, find out who has touched it and why it looks as it does. Then make the smallest change that does the job. Tidying usually means merging, hiding and moving. Building a cleaner deck from the start throws away what others have settled. It is right when the results underneath have been replaced or the person asks for a new structure, and then go through the old deck to see what has to come along.

- If you remove or replace a slide, see what only that slide gave: a definition, a condition, comments attached to it.
- After any move, follow what pointed to it: lead-in sentences, numbers, the outline, the conclusion, the script.
- Find the slide by its content. The number printed on it and its position can differ when slides are hidden.
- Tell people everything you changed, the order and reworded titles included. A change that nobody mentioned gets noticed at the worst time.
- A typo is simply fixed. A wish to redraw the chart while you are there is mentioned.

The first two are hard to do by reading, because in the new version nothing shows that something is missing. Keep a copy from before, and compare:

`uv run scripts/decks.py before.pptx after.pptx`

It prints what moved, went, came or was hidden, titles before and after, numbers and pictures that changed on a slide, also inside charts and tables, where an old number still stands on other slides or in the notes, slides whose notes stayed as they were, and the sentences that point to another slide. It also answers "what did they change since last week?" for a deck that someone else worked on. Then look yourself at two things: what only the slides that went had explained and later slides still use, and the new pairs of neighbours, which you say aloud. The list is a draft of your report on the changes. It does not say whether the new order is better. For LaTeX Beamer compare the sources (`git diff --word-diff`) and pull out the titles with `grep -nE 'frametitle|begin\{frame\}' talk.tex`; the skill `econ-slides`, if you have it, brings programs for such decks.

Asked "is the flow fine now?", answer that first, then name the places where it breaks and the fewest moves that mend them. A new order for the whole deck is seldom what was asked, and it makes everybody judge everything again. If you believe the deck needs one, say so in two sentences and offer it.

When asked to rearrange, find out which slides people have a stake in: asked for by the lead, edited by hand, agreed in a meeting. The file seldom shows it, so look in the comments and notes, or ask. Where two slides overlap, that one usually stays and the other is folded into it. That a slide is new says nothing by itself. New slides can be what the next meeting is about, and they can be what was added in a rush the night before.

If your order turns on something you cannot know, such as whether the room still doubts the problem, give your order, name the fork in a line or two, and say what the other order would look like. Keep the reordering apart from proposals to drop, so that each can be accepted alone.

A comment that asks for something definite, a chart before the difference, this block at the front, is a request: do it, or say why not. One that says "confusing" or "why?" shows where a listener stumbled and not what to build. One slide for each of those makes a deck that answers comments. Ask which step they could not follow, and repair it there, which may be an earlier slide. Several comments often come from one gap. "Someone asked for it" is no reason to keep a slide, and it is no reason to pass over the comment either: say what you did not do, and why. What the lead has edited by hand shows best what they want, for the part they touched. If they went over the titles, the text below is still open.

## Before you hand it over

- Read the titles in order once more. Is it still one story, and could any slide stand anywhere without being missed? `uv run scripts/decks.py talk.pptx` prints them in show order with the words on each slide and marks hidden ones. Exported decks often have no title placeholders; then it takes the largest text near the top and puts a question mark before it. Where does the room first meet each word it may not know?
- Render the deck and look at every changed slide: `soffice --headless --convert-to pdf talk.pptx`, then `pdftoppm -r 60 -png talk.pdf seen`. What is noticed first, and can the back row read it? A text box that slid off the page shows here and in no list of changes.
- Does one quantity have one value and one name in the whole deck?
- Would someone who never saw your conversation with the user understand every word?

These are for you, not for the reply. In the reply, say what you opened or ran and what it showed, and give the presenter the titles in their new order, one sentence on the intent of each new or changed slide, what you took out, and the questions to prepare for. The person who stands in front has to own the story, and a deck they have to read in order to know what it says is not finished.
