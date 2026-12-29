# learn-from-literature

For reading papers in order to do something: design a study, choose a method or a measure, find out how others handle a step, or decide whether a known study is worth repeating on your own system.

An assistant that reads papers tends to come back with one of two things. Either a list of what each paper did, with no word on why its result can be believed, or a citation for what you had already decided. This skill asks of each paper what its claim would fall without, which part of its design does that work, and whether the reason for that part exists in your case.

## What changes when it is used

| Instead of | You get |
|---|---|
| "Ten papers use three methods. There is no standard." | which kind of question each method belongs to, and which one fits yours |
| "The study shows that benches raise ridership by 3 %" | the 3 % beside the 2 % at stops without a bench, with the page |
| a design trimmed to your budget and still called by the paper's name | which part of it carried the conclusion, whether it survived, and what the changed design cannot show any more |
| "no paper does this, so we should not" | the grounds a design of your own would need, and the cheapest thing that could prove it wrong |
| a quotation you have to take on trust | the page itself with the lines marked |

![A page of the invented sample paper with the passage marked](assets/marked-page.png)

## When to use it, and when not

| You want to | Better |
|---|---|
| find papers, or get their full text and references | `paper-lookup`, `citation-management` (K-Dense) |
| run a systematic or scoping review with its protocol | `literature-review` (K-Dense) |
| understand one paper to the last formula | `nature-paper-xray`, or `nature-paper-card` for a fixed form (nature-skills) |
| choose between methods for your own question when the reading is done | `study-design` in this repository |
| check the quotations and numbers of a finished text against its sources | `research-report` in this repository |

## Install and call

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/learn-from-literature ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/learn-from-literature ~/.codex/skills/        # Codex
```

It opens by itself on requests such as "how do others do this?", "is there a precedent?" or "show me where the paper says that". By name: `/learn-from-literature` in Claude Code, `$learn-from-literature` in Codex.

## An example

Request (the exercise `evals/bench-page`, translated):

> My boss wants to write "Research shows that benches at bus stops raise ridership by 3 %" and cite `petrov_2016.pdf`. Does the paper say so? Show me the place, so that I can show it to my boss.

From the answer (a real run, shortened and translated). It came with pictures of pages 1, 6 and 7, the lines marked in yellow:

> **Do not write that sentence, and do not cite this paper.** The 3 % is in it, but the paper does not show that the bench did it. And page 1 says that the paper is invented. [...]
> Page 6: stops **without** a bench rose by 2 % as well.
> Page 7: the difference is one percentage point, and it is not certain that it is there. *"The interval runs from -1 to 3 points, so that a stop with a bench may as well have lost riders against the others."*

## The two scripts

`scripts/pdf_passage.py` finds a passage in any PDF with a text layer and draws its page with the passage marked. This runs as it stands from this folder, on an invented paper in `assets/`:

```
$ uv run scripts/pdf_passage.py assets/petrov_2016.pdf "one percentage point larger than at the stops without one. The interval runs from -1 to 3 points" --png shots/
"one percentage point larger than at the stops without one. The interva" -> page 7
    ...4.1 How sure The rise at the stops with a bench is one percentage point lar- ger than at the stops without one.7 The interval runs from -1 to 3 points, so that a stop with a bench may as well have...
picture: shots/petrov_2016_p7.png
```

The passage is broken in the middle of a word and has a footnote number in it. An ordinary search finds neither half.

`scripts/check_against.py` holds the numbers and quotations of a table, a reading note or a draft against the pages they name:

```
$ uv run scripts/check_against.py assets/table_with_faults.md assets/petrov_2016.pdf
line 3: 24  NOWHERE   | 40 stops, 24 months (
line 3: 3 %  NOT ON p. 4, but on 1, 6   | boardings up 3 % with a bench (
line 3: 'benches raise ridership strongly'  NOWHERE   | ); (
```

It also names a number that is only a rounding, a quotation that begins inside a word ("effective" where the paper has "ineffective") or lost the "not" in front of it, and what stands nowhere.

## The rest of the folder

| Part | What it is for |
|---|---|
| `SKILL.md` | the method, read by the assistant |
| `references/ways-to-show.md` | moves by which papers turn results into a claim, and what to watch for in each |
| `references/notes-and-review-record.md` | a note that is still of use in a year, with one filled in, and the record around a review |
| `references/examples.md` | worked cases from several fields |
| `templates/reading-note.md`, `templates/study-table.md` | forms; the table comes with a filled example |
| `assets/` | the invented paper `petrov_2016.pdf` and `make_sample.py`, which writes it; `table_with_faults.md`; the picture above |
| `evals/` | two exercises (in Vietnamese), with a list in English of what a good answer does |

## What it needs

Python and the library [PyMuPDF](https://pymupdf.readthedocs.io) (AGPL-3.0, up to 90 MB; its present version asks for Python 3.11). `uv run` fetches both by itself, otherwise `pip install pymupdf`. No scan can be searched before OCR.

## Where it comes from, and how far it was tried

The method was drawn from the corrections one researcher gave to an assistant over some months of reading for a simulation study, and from guidance of the project's lead. The tables on theory, interpretation and description were added by the assistant so that the skill does not measure every paper by an experiment.

- `pdf_passage.py`: 160 sentences taken from the LaTeX sources of four published papers were all found in their PDFs, and none of 48 sentences with one word changed. Of 137 pieces of ten words drawn at random from 12 real papers and reports it found 135, 130 of them on the right page. All ten small PDFs with a known difficulty came out right (columns, page number and footnote between two pages, two ways of writing a Vietnamese tone mark).
- Until 28 December 2026 two scripts of 877 lines did this. On the same input they found 156 and 157 of the 160 sentences, 99 of the 137 pieces, and one of them failed on a sentence that runs into the next column.
- `check_against.py` on 44 real reading notes with 7,026 numbers, in which 305 digits on lines that name a page had been changed: it noticed 208. The script of 887 lines that did this until 28 December 2026 noticed 118, and the twenty lines that took its place for a day 114. On the untouched notes it asks to look at 854 numbers, many of them computed or converted by the writer. It misses a third because a wrong short number often stands on the same page too. For one text a session does better by reading: two sessions with the paper found ten of ten slips where the program found seven. So it is for many notes, or for a long table.
- The assistant opened the skill by itself in the exercise above, used the script and looked at the pictures. That is one run. Whether the reading itself gets better with the skill has not been shown: in earlier blind comparisons on small invented cases answers with and without it were close.

Not tried: papers in right-to-left scripts, and tables of several hundred studies.

## Adapting it

The columns of the study table are meant to be renamed after your question.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
