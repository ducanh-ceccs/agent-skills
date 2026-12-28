# Long recordings

For a recording too long to keep in view while you write, or a shorter one where much hangs on the minutes. Where that begins depends on the talk and on who writes: in one trial on 70 minutes, a strong model that simply read the transcript kept at least 15 of 16 requests. What gets lost in a long meeting is seldom the headline. It is the instruction given in passing in the middle, the chart somebody asked for while another chart was on the screen, and whatever was said in the last stretch, after everyone thought the meeting was over.

This way of working comes from about forty meetings of a research team, most of them one to three hours long, transcribed by machine and held in two languages at once. Whoever wrote the first summary could not see what was missing from it. Each step below found something that the step before had not.

## Before reading

Look at what the transcript says about itself: made by speech recognition or corrected, which parts are missing, whether speakers are labelled and whether the labels hold. Machine labels often swap sides after a pause, or give a whole hour to one person. Forms of address, who shares the screen and who answers for which piece of work tell you more. When much depends on who said what, ask first whether the recording can be labelled where it was made.

Write down the words the machine gets wrong every time, such as names, acronyms and technical terms, with what they stand for. One such list at the top of the notes explains dozens of odd sentences, and the next meeting will need it too.

Keep the transcript as it is. Corrections go beside it, with who made them. The working notes are a file of their own next to the transcript: the minutes are written from them, and they stay when somebody asks in a month where a line came from.

## Read a piece, note it, read the next

Cut the transcript into pieces you can read with care. After each piece, write into the notes at once, under the issue the piece belongs to, and only then read on. In a first pass that reads everything and writes at the end, the notes thin out from the middle. In the case we could count, a second pass done piece by piece added a fifth to the notes, all of it from passages the first pass had read.

Put the place beside each point while you write, as a line number or a time: `[118]`, `[118]-[131]`, `[0:42:10]`. It costs nothing at that moment. Later it lets anyone check a point in seconds, and it makes the last step below possible. Give the few lines a point rests on, since a range that spans half the meeting proves nothing.

Requests and next steps are noted wherever they fall, each under its issue. The recap at the end of a meeting names the ones people still remember.

## Hold it against what people wrote by hand

Ask for the notes of those who were there, a photo of a page included, and go through them line by line. If there are none, use the slides or the agenda that were shown, and note for each remark which page it was about. In one meeting of ours a page of handwriting held eight points that the summary lacked. All eight turned out to be in the transcript, most of them in one long closing stretch that had been skimmed. If a handwritten point is really not in the recording, keep it and say whose note it is.

An automatic summary from the meeting tool is worth the same comparison. It is quick, usually right about the topics, and reads the whole recording with even attention. In one of our meetings it listed a standing request that the careful summary had missed. In the same meeting it reported as settled a choice that the lead reopened near the end, and it gave most tasks to "the team". So take from it what to look up, and not what was decided.

## Look for a reversal before recording a decision

Search the rest of the meeting for the same topic. "Order the larger room" at minute twenty may have become "wait until the numbers are in" at minute seventy. A withdrawn decision recorded as if it stood does more harm than one left out, because people act on it. Where the talk went back and forth and never closed, that is the state to record: open, with what each side said last.

## Find what nothing points to

Write the line of the transcript beside each note, as `[118]` or `[118-131]` (`nl -ba transcript.txt` prints it with its line numbers). Then:

```python
import re
from collections import Counter
lines = open("transcript.txt", encoding="utf-8").read().splitlines()
notes = re.sub(r"\]\s*[-\u2013]\s*\[", "-", open("notes.md", encoding="utf-8").read())      # [118]-[131] as [118-131]
named = Counter()
for inner in re.findall(r"\[([\d\s,;\u2013-]+)\]", notes):
    for part in re.split("[,;]", inner):
        ends = [int(n) for n in re.findall(r"\d+", part)]
        if ends and ends[-1] - ends[0] < 40:             # a wider range does not show that anyone read it closely
            named.update(range(ends[0], ends[-1] + 1))
words = [len(t.split()) for t in lines]
seen = {i for i, n in enumerate(words, 1) if named[i] and named[i] * 300 >= n}      # a long line needs a note for every 300 words
gaps, run = [], []
for i in range(1, len(lines) + 2):
    if i in seen or i > len(lines):
        gaps.append((sum(words[k - 1] for k in run), run[:1], run[-1:]))
        run = []
    else:
        run.append(i)
print("covered:", sum(words[i - 1] for i in seen), "of", sum(words), "words")
for n, first, last in sorted(gaps, reverse=True)[:12]:
    if n >= 20:                                          # 60 to 80 for a long meeting
        print(f"\n{n} words, lines {first[0]}-{last[0]}:", " ".join(lines[first[0] - 1:last[0]])[:400])
```

It lists the stretches that no place in your notes falls in, longest first. Reading your own notes again cannot show this, since a gap looks like nothing. A line of the transcript can be one person's turn of six minutes, and a note at its start hides a decision at its end. So one place stands for 300 words at most. Shorter lines give a sharper answer: `fold -s -w 300 transcript.txt` before you begin to take notes.

Expect most stretches to be harmless. On ten real meetings it listed between none and 24, about eight on average. In the two whose stretches we read by hand, 5 of 34 held something the summary lacked, among them a standing request that surfaced only two days later, when the next meeting was being prepared. The others were small talk, someone looking for a file, or points already noted under another place. So the list is a reading list and not a score. What was left out on purpose, such as private talk after the meeting, has no business in the notes and need not be quoted anywhere.

Look also for decisions and tasks that carry no place, since those are the lines somebody will want to trace.

## Ask what will be looked up in a month

From the transcript, list what someone may want to know later: who was told to do what, what was promised, refused or agreed under a condition, and by when. This works best when the list comes from a reader who has not seen the draft, a colleague or a fresh assistant session. Then look only at the headings, decisions, to-dos and open points of the draft. A task whose condition is missing there is half an answer. (The idea of this test is from the `meeting-minutes-taker` skill in daymade/claude-code-skills, MIT.)

## What could not be heard

Where a key phrase is garbled or makes no sense where it stands, keep the words as they are and mark them as uncertain. An owner, a date or a number that rests on such a passage goes to the open points until someone has listened to the audio or asked the speaker.

## What to tell the person responsible

Which parts were not recorded, which names or numbers are uncertain, which lines were added in the later passes, and what you could not settle. The added lines are the ones to read first. An objection worded as consent ("fine, go ahead, but I did warn you") and agreement by silence are not found by any of these steps.
