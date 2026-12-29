# One content, several versions

For when the same result stands in a report, slides, a paper, an abstract, a second language, on a shared drive and on your own disk. It fails in two ways. The number is repaired in one place and lives on in the others. Or a stale copy is overwritten, and with it goes the one correction that somebody had made only there.

Contradictions inside one manuscript have a tool of their own: the question to a fresh reader in `research-manuscript`, or `core/consistency-sweep.md` of the skill `nature-shared`. For two versions of a deck there is the program `decks.py` of the skill `research-slides`. This page is about what lies between documents.

## Which one leads?

Ask it for each kind of statement, since one folder can have several leaders. A number is led by the table a program wrote, a definition by the methods of the report, a decision by the record of the day, the wording by the text its owner approved. The report is a copy too. When the list of members behind it was cleaned last week, the report has to follow as well as the leaflet, although somebody told you to take the number from the report.

- **Newer, tidier or "final" does not make a leader.** A name that stays put does: a date, a commit, a release number.
- **Look what the stale copy knows better before you overwrite it.** Corrections are made where a fault is noticed, which is often a slide on the evening before a talk. Carry that one back first.
- **Let each copy say what it was made from:** "from the report of 28 May, table 2". One line, and it is the only way in which somebody with two printouts can tell which is older.
- **A download from a shared drive is a photograph.** Fetch it again right before you compare or upload. Tell versions by time and content and not by the name of the last editor, and check an exported "old version" by its content, because some services hand out the present one under that name. Replacing a shared document by a file can cost the comments in it.
- **For two languages, agree which one holds,** usually the one that was reviewed. Contracts and treaties do the same, because without it both count equally (Vienna Convention on the Law of Treaties, article 33).

## What has to follow

| What changed | What follows | Where it hides |
|---|---|---|
| a number | every place that has it, and everything computed from it | in words ("a third", "twice as long"), in notes under slides, in charts saved as pictures, behind the decimal comma of the other language |
| a definition | every number made by the old one, also where the digits happen to agree | two texts with the same figure that mean different things, and nothing looks wrong |
| a conclusion | title, abstract, last slide, recommendation, and whatever was proposed because of it | sentences without any number |
| the wording | nothing, unless the word is a term used elsewhere | |

Begin with the abstract and the summaries, which are read most and corrected last. In six medical journals between 18 and 68 % of the abstracts held data that differed from the article or were not in it (Pitkin et al. 1999, abstract read).

Turn Word and PowerPoint files into text (`markitdown talk.pptx > talk.md`), then search for the old value, its rounded form and its words, in each language: `grep -rnE '41[.,]200|41 thousand|bốn mươi mốt' .` A search finds what you know to look for. It does not find a picture, so hold the date of each chart against that of its table. And it does not find a definition that differs. For that, put two of the texts side by side and ask one question: where do they say something different about the same thing? A translation is also read for strength, since "suggests" often comes back as "proves".

Rounding for the audience is no contradiction. "About 41 thousand" may stand on a slide while the report has 41,200.

If you were asked for one place only, change that one and name the others with their new values. Leaving them unmentioned is the fault people notice in the meeting.

## Fewer numbers typed by hand

When the same numbers go into several texts and will change again, let a script write them into one file and let the texts name them. With Quarto that file is `_variables.yml`, and `{{< var visits >}}` in `report.qmd` and `slides.qmd` gives Word, HTML and PowerPoint with the same value. For a single text `pandoc --template=text.md --metadata-file=numbers.yml` does it, with `$visits$` in the text. MyST does it for results of notebooks (read, not run).

The word beside the number stays behind. When this was tried, a report and its slides both followed the corrected table, and the right number stood beside a share in words that had been written for the old one. So let the script write shares and counts as well ("4 of 5"), or read the sentences. For a text that is written once, or where others work in Word or on a shared drive, this is more trouble than it saves. A list of the places that hold the number, kept beside the table, does the job there.

## Two people, two copies

1. **Find the version each of them started from.** If the other copy began before your last addition, that addition is missing there because it was never seen. It was not deleted.
2. **Compare each copy with its own starting point,** sentence by sentence, without regard to order and line breaks. A moved paragraph hides the word that was changed in it, and new line breaks make an ordinary diff mark everything:

   ```bash
   one() { pandoc -t gfm --wrap=none "$1" | sed -E 's/([.!?]) +/\1\n/g' | sort; }      # bash; .docx or .md, one sentence on each line
   diff <(one started_from.docx) <(one theirs.docx)
   ```

   On a page of rules with every line wrapped anew and two paragraphs moved it printed the five changed sentences and nothing else. Look at the order of the sections separately. Tracked changes that are still open count as accepted here.
3. **Sort what you find.** Changed by one of the two: take it over and say so. Changed by both: a question to both, and until then the text shows that it is open. A "not" that is gone, or a sentence whose reason no longer fits it: ask, since it is probably a slip.

`git merge-file mine base theirs` marks the places that both have changed. It needs the right base and equal line breaks, or it marks half the text.

## What is already out

A letter, a handout, a preprint, a figure in somebody else's talk. Leave the sent text as it was, since it shows what people were told. Ask who has it, which statement in it has changed, and what they will do on the strength of it, by when. Those who are about to act hear it now: the wrong and the right sentence side by side, and what it means for their decision. For the others the next version is enough, with a line on what changed. Where the old one can be found in public, the correction belongs in the same place, as a new version of the record or a correction at the journal, because that is where the next reader arrives.

## A worked case (a swimming pool, invented)

*Asked:* "The attendance on slide 6 is wrong, it is 41,200. Please correct it."

*Opened:* the report has 41,200, from the table of March. The table was replaced in May, when school classes were taken out, and now gives 38,900. The leaflet for the district says "over 40,000 visits". Slide 9 divides the subsidy by the old figure.

*Too little:* slide 6 now says 41,200.

*Too much:* a new deck, a new report, a new leaflet.

*Fitting:* slide 6 corrected, and in the reply: "41,200 still counts the school classes. Since May the table leaves them out and gives 38,900, and slide 2 describes the new way of counting. I would use 38,900; tell me and I change it. Slide 9 then becomes 5.08 euros for each visit instead of 4.80. The leaflet says 'over 40,000' and has been with the district since April. They decide on the opening hours next week, so they should hear it from you before."

When you hand over, say which version led, what has followed, what you could not reach, and who has to be told.
