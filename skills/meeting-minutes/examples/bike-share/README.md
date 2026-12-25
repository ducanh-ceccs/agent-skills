# One meeting, from the last minutes to the finished ones

An invented team of three looks after shared bikes. Ines leads, Omar and Lan do the work. Read the files in the order of their numbers.

| File | What it is |
|---|---|
| `1_previous_minutes.md` | Minutes of 2 March |
| `2_version_omar.md`, `3_version_lan.md` | What each of the two wants to bring to the next meeting |
| `4_before_the_meeting_weak.md` | A first merge |
| `5_before_the_meeting_good.md` | The document that went out |
| `6_transcript.txt` | Machine transcript of the meeting on 18 March |
| `7_notes_with_places.md` | Working notes, with the line of the transcript beside each point |
| `8_after_the_meeting_weak.md` | Minutes as they often come out |
| `9_after_the_meeting_good.md` | The finished minutes |

## Before the meeting: what changed between 4 and 5

- **The request made in passing is back.** On 2 March Ines asked for the figures by hour. It stood in the discussion and not in the to-dos, so the weak version misses it, and with it the main result.
- **The contradiction is explained instead of voted on.** 31 to 22 and 12 to 11 come from the same log. Omar counted all hours, Lan the weekday mornings. Split by hour, both fit, and they say something neither version said: the run helps the evening.
- **The result comes in steps.** What we know, what we should expect, what we compared, what came out. Someone who disagrees can say with which line.
- **The blocker is a real one.** "The comparison is not finished" is work. A log that only the city can ask for is not something more work would solve.
- **Nothing is decided that nobody decided.** Omar's wish to extend to five stations had become a decision in the weak version. In the good one there is a proposal, marked as not yet discussed, with its reason.
- **The options are options.** "Permanent, stop, do nothing" leaves the thinking to Ines.
- **The updates are new.** Cleaning the log and picking the stations stood in the minutes of 2 March.

## After the meeting: what changed between 8 and 9

- **The date is the final one.** June was withdrawn later in the meeting in favour of 30 April.
- **The idea is an idea**, and the by-hour figure is a way of working, so neither is a decision or a task.
- **The number nobody understood is not in the minutes as a fact.** "Fif- fifteen, or fifty" became 50 in the weak version.
- **A statement is kept as a statement, with its name.** "Within a day" stands beside the observation that it does not fit, and beside Lan, because it still has to be checked and somebody has to know whom to ask.
- **Tasks have a result and somebody to ask.** Where the machine's labels do not show who offered, the minutes say so.
- **Who asked whom is gone** everywhere else, and nothing people may look up went with it.

## What reading the notes again would not have shown

The notes in file 7 look complete. The check against the transcript says otherwise:

```
$ python3 ../../scripts/transcript_gaps.py 7_notes_with_places.md 6_transcript.txt --show 1
19 places in the notes, counted by lines, cover 58 % of the 830 words of the transcript

2 stretches of 80 words or more that no place falls in, 35 % of the words, longest first:
  lines 44-49  152 words  Speaker 1: Good, I think that is everything. Thank you both. Speaker 2: Thanks. I will stop the, ah, how do I  ...
  lines 31-38  142 words  Speaker 1: Sorry, someone is at the door. One moment. Speaker 2: Did you see the match yesterday? Speaker 2: O ...

--- lines 44-49
44  Speaker 2: Okay.
45  Speaker 1: Good, I think that is everything. Thank you both.
46  Speaker 2: Thanks. I will stop the, ah, how do I stop this.
47  Speaker 1: The red button. Oh, before you go, one more thing. The council leaflet goes to print on Friday and they asked me for a sentence about the trial. Please do not give them thirty-one to twenty-two. (line shortened here)
48  Speaker 2: I can write that.
49  Speaker 1: Perfect. Now the red button.

Read each one again and decide: nothing for the minutes, already noted under another place, or missing.
```

One of the two stretches is about soup and a kitchen. The other is the request for the leaflet, made after "I think that is everything", with a deadline on the next day and a clear wish about what not to print.
