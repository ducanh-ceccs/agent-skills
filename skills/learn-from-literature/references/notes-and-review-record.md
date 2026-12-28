# Reading notes, and the record around a review

For when what you read has to be of use later: to you in another session, to a co-author, or to someone who checks a claim months from now. A team that reads with an assistant can write hundreds of notes in a few weeks. Most of their value is decided by a few things that take a line each, and that are easy to leave out because the reader of today does not need them.

All examples are invented.

## What a note is for

A good note lets a later reader do four things without opening the paper: understand what was asked and found, set it beside other papers, take a formula, an assumption or a dataset from it with confidence, and see what the paper did not do. Ask which of these the note in front of you will be used for, and write that part with care. A note that will only decide whether the paper deserves a closer reading can be ten lines.

## Say how far you read, and why

The same paper is read to three depths, and a note is honest only about the one it reached.

| Reading | What it is for | What the note can carry |
|---|---|---|
| A look | deciding whether to read on | what the paper is about, its main claim as the authors state it, whether it bears on your question |
| A reading for comparison | setting it beside other studies | the question, the setting, the design, the findings with their place in the paper, the limits the authors name |
| A reading to rebuild | repeating or extending the method | all of that, and the equations, data, parameters and checks, held against the supplement or the code |

Put at the top who read it (a person or a program), on which date, which version (preprint, journal, with or without the supplement), which parts, and for what purpose. Searching a paper for a phrase and reading the paragraph around the hit is not a reading of the paper. It can still be worth a note, and the note then says that this is what was done. A later reader who finds "the paper does not treat night shifts" needs to know whether someone read the methods or searched for "night".

For the same reason keep three kinds of empty apart: the paper has no such part, the part was read and does not report it, and it was not looked for or a search found nothing. Only the second is a statement about the paper.

Leave one more line for whether a person has checked the note. A note written by a program and read by nobody is a useful pointer and a weak source, and it looks the same as a checked one unless it says so.

## Whose sentence is it

Four kinds of sentence stand in a note, and they are worth telling apart wherever a reader could mix them up:

- what the paper reports (a number, a set-up, a result), with the page, figure, table or equation;
- what the authors claim or conclude from it, which may be wider than what they report;
- what you make of it, including your view of why they did something and of what it means for your own work;
- an idea of yours that the paper set off.

The summary line and the research question deserve the authors' own statement, quoted or closely paraphrased, with its page. Your framing of what the paper is good for comes after it and under your name. The history of the field as the paper tells it is the authors' framing too, and has not been verified by your reading it there.

Give a place only as precisely as you have it. A page number belongs in the note when you saw the page. If you worked from text without reliable pages, give the section, the figure or the table. If you had the abstract, say so, and do not describe a method you did not see. When the text, a table and the supplement of one paper disagree, write down both values with their places, since choosing one silently hands the reader a fact the paper does not contain.

## One paper, one note

Before you write, look whether a note exists, under the title, the identifier and the first author's name, because one paper often sits in a library in several files. If it does, read it first, open the paper only for what the note lacks, and add a dated part that says who read what this time. A second note on the same paper splits what is known about it, and the next reader finds one of the two.

When an old sentence in the note turns out wrong, leave it where it is with a short mark that points to the dated correction. A reader who only reads the summary then meets the correction, and a reader who quoted the old sentence can see what happened to it.

When several readers or helpers work in parallel, give each paper to one of them, and tell each which notes exist. Afterwards check that no paper has two.

## The record around a review

The prose of a review can be good while nobody can tell what it stands on. Four small records carry that, and they are kept while the work is done, because they cannot be rebuilt afterwards.

**What was searched.** For each search: the date, where, the words, how many came up, and how many were looked at. A search that failed (no access, a time-out) is noted as failed, which is different from finding nothing. Without this, "the literature does not treat it" cannot be told from "one phrase in one search box".

**What was found, sought and read.** Keep the counts apart: what the searches returned, what you tried to get in full, what you got, what you read and to which depth. Several reports of one study (a preprint, the article, a follow-up) are one study and are counted once. An identifier that resolves shows that a paper exists. It does not show that the paper supports the sentence it is cited for. For a systematic review the counts follow a standard (PRISMA); take them from the skill `literature-review`, if you have it.

**The study table.** One row per study, columns named by the scientific idea (what was held fixed, what varied, on what system, measured how). A cell is filled only from a paper that was opened, with the place it came from, by whoever opened it. A cell taken from another review, an abstract or memory is marked as that or left empty. An empty cell is information. A filled one that nobody can trace is the most expensive thing in a review, because it will be copied. `templates/study-table.md` is such a table, blank and filled. The lines at the end of this page find the cells without a place and the numbers that do not stand where the table says.

**What could not be obtained.** For each paper, dataset or page: the reference, why it was wanted, which routes were tried, and what a person would have to do to get it. Keep these in one place. A review that leaves out the paper it could not get reads as if that paper did not matter.

A municipal library asks whether longer opening hours raise the number of loans. The review finds eleven studies. Its record says that two searches were run in one catalogue on one day, that fourteen reports were sought and twelve obtained, that two of the twelve describe the same trial, that seven were read in full and four only in their methods and results, and that the one national study everybody cites sits behind a paywall and was not read. The reader of the review now knows what "most studies find a small rise" rests on, and what to fetch before deciding.

## A note, filled in

The paper is invented. The form is `templates/reading-note.md`.

> **Petrov 2016, Benches and boardings**
>
> *Read by* an assistant on 3 May, journal version without the supplement. *Read for* a comparison with our own stop counts. *Parts read:* all but the regression appendix (p. 11-13). *Checked by a person:* no.
>
> *In the authors' words.* They ask "whether a bench brings riders to a stop" (p. 2) and conclude that "benches raise ridership modestly" (p. 9).
>
> *What the claim stands on.*
>
> | Set against each other | In what they differ | What came out (place) | What that lets them say | What else differs |
> |---|---|---|---|---|
> | 20 stops before and after the bench | the bench, and a year | boardings up 3 % (Table 2) | nothing yet: the year may have done it | everything that changed in the city |
> | the change there against the change at 20 stops without a bench | the bench | 1 point more (Table 2; the interval runs from -1 to 3, p. 7) | that the bench did little, or something too small to see here | drivers chose which stops got one (p. 9), perhaps the busier ones (ours) |
>
> *Worth taking over exactly.* A boarding is counted when the front door opens and the weight rises (p. 4). Our counters count people who pass.
>
> *Limits.* Theirs: one city, drivers chose the stops (p. 9). Ours: the interval includes no change, and the conclusion on p. 9 does not say so.
>
> *Not there.* How long people sat is not reported (p. 3-9 read). Whether the supplement has counts by hour was not looked at.
>
> *For us (ours).* The second group of stops is what to copy. The 3 % in the abstract is the number everybody cites, and it is the one without the comparison.
>
> *Later.* 20 June, the same assistant: appendix read. The interval on p. 7 is for all hours; at noon alone it is wider (p. 12).

What makes this note useful in a year is in four places. It says that a part was not read, and later that it was. It keeps the authors' "modestly" beside an interval that includes no change, and marks which of the two remarks is ours. The fifth column of the table holds the doubt. And the last line for us says why the famous number is the wrong one to cite.

## Would it work for a stranger, months later

- Can they tell how far the paper was read, by whom, and in which version?
- Can they find each important number again, at the place the note gives?
- Can they tell the authors' statements from yours?
- Does the note say what the paper did not do, and whether that was read or only not found?
- Is there one note for this paper, with its corrections in view?
- For a review: could they repeat the search, and do they know which papers are missing and why?

## Hold a study table against its papers

For a table in the form of `templates/study-table.md`, with the PDFs in one folder:

```python
import re, sys                                                 # python3 check_table.py studies.md pdfs/
sys.path.insert(0, "scripts")                                  # the folder of pdf_passage.py
from pdf_passage import load, plain

for line in open(sys.argv[1], encoding="utf-8"):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    pdf = next((c for c in cells if c.endswith(".pdf")), None)
    if not pdf:
        continue
    doc, text, at = load(f"{sys.argv[2]}/{pdf}")
    page = {p.number + 1: p.get_text() for p in doc}
    has = lambda n, number: re.search(r"(?<![\d.,])" + re.escape(number).replace(r"\ ", r"\s?") + r"(?!\d|[.,]\d)", page.get(n, ""))
    for cell in cells[3:-1]:                                   # without study, file, how far read, and the last column, which is ours
        pages = [n for a, b in re.findall(r"\bp\. (\d+)(?:-(\d+))?", cell) for n in range(int(a), int(b or a) + 1)]
        said = re.sub(r"\([^)]*\)", "", cell)
        if said.strip() and not re.search(r"\((p\. |Table|Fig|abstract)|no such part", cell):
            print(cells[0], "| no place:", cell[:60])
        for quote, number in re.findall(r'"([^"]{8,})"|(\d[\d.,]*\d(?:\s%)?|\d(?:\s%)?)', said):
            if pages and number and not any(has(n, number) for n in pages):
                print(cells[0], "|", number, "not on p.", *pages, "but on", [n for n in page if has(n, number)] or "no page")
            if quote and plain(quote) not in text:
                print(cells[0], "| not in the paper:", quote)
```

It needs PyMuPDF (`uv run --with pymupdf python check_table.py ...`). Read each line it prints on the page: a number that is there may still be the number of something else, and one that is not may stand in a figure. When a whole row fails, ask whether the file is another version of the paper than the one the row was made from.
