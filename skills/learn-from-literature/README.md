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
| check the quotations and numbers of a finished text against its sources | `research-report/scripts/in_source.py` in this repository |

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

## The three scripts

They work on any PDF with a text layer. The commands below run as they stand from this folder, on an invented paper in `assets/`; the output is shortened.

**`pdf_show.py`** draws the page with a passage marked.

```
$ python3 scripts/pdf_show.py assets/petrov_2016.pdf "one percentage point larger than at the stops without one. The interval runs from -1 to 3 points" -o shots/ --crop
assets/petrov_2016.pdf, page 7 of 10: shots/petrov_2016_p7.png (831 x 281)
  ...The rise at the stops with a bench is >>one percentage point lar- ger than at the stops without one.7 The interval runs from -1 to 3 points,<< so that a stop ...
  passed over in the middle, so read it on the page: [7]
```

The passage is broken in the middle of a word and has a footnote number in it. An ordinary search finds neither half.

**`study_table.py`** holds a table of studies against the papers.

```
$ python3 scripts/study_table.py assets/table_with_faults.md --papers assets
line 3, Petrov 2016, "System or people, how many": 24 is nowhere in the text of petrov_2016.pdf
line 3, Petrov 2016, "What came out": 3 % is not on page 4 but on page 1, page 6 of petrov_2016.pdf
line 3, Petrov 2016, "What came out": "benches raise ridership strongly" is nowhere in the text of petrov_2016.pdf
line 4, Adeyemi 2020, "What came out": names Fig. 3, and the study was read only as an abstract
line 4, Adeyemi 2020: filled, and no place is named: "System or people, how many"
```

**`pdf_find.py`** finds a phrase and gives the page, or prints pages to read. It also searches text and Markdown files.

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

Python 3.9 or later. For PDFs either poppler (`pdftotext`, `pdftoppm`) or the Python library PyMuPDF; the scripts say what to install when both are missing. No scan can be searched before OCR.

## Where it comes from, and how far it was tried

The method was drawn from the corrections one researcher gave to an assistant over some months of reading for a simulation study, and from guidance of the project's lead. The tables on theory, interpretation and description were added by the assistant so that the skill does not measure every paper by an experiment.

- `pdf_show.py`: a set of 48 passages, marked by hand for earlier work on 14 pages of 7 real reports and papers, came out on the same 14 pages, with either PDF tool. Of 557 pieces of running text drawn at random from 100 papers, 516 were marked on the right page and 6 on another page with the same words. Of the 35 not found, most ran across a heading or a caption, and for 34 the longest part that the script names was on the right page. Of 50 pieces from Vietnamese documents, 48 were found.
- `study_table.py`: on one real table of 11 rows, 63 of 72 numbers and quotations stood on the page named and 9 did not. Opened by hand, five of the nine came from a row made with the journal print while the file at hand was the authors' manuscript, and the others from a page that the table had left out. The script now says when a row looks like the first kind.
- The assistant opened the skill by itself in the exercise above, used the script and looked at the pictures. That is one run. Whether the reading itself gets better with the skill has not been shown: in earlier blind comparisons on small invented cases answers with and without it were close.

Not tried: papers in right-to-left scripts, and tables of several hundred studies.

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): of 119 sentences from four published papers `pdf_show.py` marked 118 on the page, `pdf-proof` 85, PyMuPDF at most 105. `pdf_find.py` placed 115, a short search on PyMuPDF 117; on ten hard pages (notes and running heads between two pages, two ways of writing a tone mark) it was right on ten against six.

## Adapting it

The headings that `study_table.py` knows are in the table `ROLES` near its top, in English and Vietnamese; add your language there, and the words for page and figure in `PLACE`. The columns of the study table are meant to be renamed after your question.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
