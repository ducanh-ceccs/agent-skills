# Changing code whose results must stay

For tidying a script, making it faster, moving it to another library or language, or running it with a new version of a package, when somebody already relies on its numbers. The new code will run and look better, and that shows nothing. Two things go wrong: a number moves and nobody notices, or a number moves for a good reason and nobody can say which of ten edits did it.

## 1. Say which kind of change it is

| Kind | Example | What has to be shown |
|---|---|---|
| The same calculation, written otherwise | tidying, vectorising, caching, another language | every number is the same up to rounding |
| The same quantity with a known error | fewer random draws, a coarser stopping rule, single precision | the error is small beside what is concluded from it, with a comparison sharp enough to tell |
| Another calculation | a step left out, an hour made into a day, another definition of the median | nothing here: it is a decision about the study, and belongs to whoever answers for it |

Many proposals to make something faster are the third kind and are announced as the first. If you notice on the way that you need the third kind, stop and ask.

## 2. Before touching anything

- **Run the old code as it is and compare with the stored result.** If they differ, the environment, the input or the file is not what everybody thought, and you want to know that now and not after your change.
- Run it twice. What differs between two runs of the same code (random draws, threads, a time stamp) is what you may not blame on the new one.
- Put the state away: a commit or tag for the code, checksums for the inputs, the results in a folder that the new code cannot write to, the old environment as a lock file. An old Python environment comes back in one line, `uv run --no-project --python 3.10 --with 'pandas==1.5.3' --with 'numpy<2' python old.py` (it fetches packages, so ask before).
- Save the tables between the steps as well, or at least their row counts, blanks and sums. When the end differs they tell where it began.
- For speed, measure first where the time goes (`python -m cProfile -s cumtime old.py`). It is often one line.

The old result is a record of what the code did. It is not proof that this was right. Tests of this kind are known as characterization tests or golden masters.

## 3. Compare enough

Compare every table that somebody uses, row by row, and not the total: a lost branch and a day counted for the first time can cancel almost to nothing. Then the columns nobody looked at so far, if the new results are to feed other work.

One input is not enough. The file at hand may hold no blank in its first row, no tie, no empty group, no leap day. Make a few small ones that do. Where old and new can both be called as functions, the library Hypothesis searches for the smallest input on which they part (`uvx --with hypothesis==6.179.0 --with pandas pytest@9.2.0 -q test_same.py`):

```python
from hypothesis import given, settings, strategies as st
from report import old, new                                    # both take a list of rows
trip = st.tuples(st.sampled_from("AB"), st.integers(0, 9), st.none() | st.integers(-99, 900).map(lambda k: k / 10))
@settings(max_examples=3000, deadline=None)
@given(st.lists(trip, min_size=1, max_size=8))
def test_same(rows): assert old(rows) == new(rows)
```

In a trial it needed two seconds to name two trips on which a tidy pandas version rounded a mean of 0.05 the other way.

## 4. Decide beforehand what may differ

| Change | May differ | Compare |
|---|---|---|
| names, functions, files | nothing | `cmp`, checksums |
| order of rows | the order | after sorting by a key |
| order of adding, another library, compiler or number of threads | the last digits: a relative 1e-9 is generous for ordinary numbers and 1e-5 for single precision, more where two large numbers are subtracted | `numpy.testing.assert_allclose(new, old, rtol=1e-9)` |
| random draws in another order | each number, but not the averages beyond their sampling error | many draws on both sides, difference beside its standard error; or let the new code read the old draws once |
| an optimiser or its version | the plan, when several are equally good | the value of the goal within the tolerance, and that every limit holds |
| a chaotic simulation | each path | a set of old runs with tiny changes at the start: does the new one lie among them? (done for a climate model by Baker et al. 2015) |

Choose the tolerance from this reason and not from the gap you found. Raising it until the test passes is how a real change gets in. "Floating point" explains the twelfth digit. It explains a whole item, or a thousandth of a sum, only where a tiny difference tips a rounding, a tie or a limit, and then that place can be shown.

## 5. One change at a time

Tidy, then speed up, then change the package, each with the comparison and a commit. Repairs go in none of these steps.

## 6. Where silent differences sit

Look for these in the old code before you write the new one. What is said of pandas, numpy and scikit-learn was run (pandas 1.5.3 against 3.1, December 2026).

- **Blanks and zeros.** `if not x` treats 0 as missing. `groupby` drops rows with a blank key. The sum of nothing is 0.
- **Something carried from row to row** in a loop, such as the last value, across the border between two lines, days or patients. The tidy version forgets it or keeps it within the group.
- **Definitions under one name.** Standard deviation divides by n in numpy and by n - 1 in pandas and R. The 90 % value of 1 to 12 is 10.9, 11 or 11.7, depending on the method. The middle of an even number of values, halves when rounding (Python goes to the even number, spreadsheets go up), weeks named by their first or last day, both ends of a period in or out.
- **Dates.** pandas 1.5 read 01/02/2024 as 2 January and 13/02/2024 as 13 February in one column. Version 3 stops there. When a new version refuses something, find out what the old one had made of it before you choose the way that runs.
- **Defaults that moved.** Groups without a case vanish from a table in pandas 3 (`observed`). `KMeans` tries one start where it tried ten. `d["x"].replace(-9, nan, inplace=True)` changes nothing any more and only warns. Read the release notes between the two versions for the functions this code calls.
- **Order.** Ties in a ranking, the first of equal values, files as `glob` finds them. A published chemistry script gave other shifts on another operating system (Bhandari Neupane et al. 2019); sort file lists yourself.

## 7. When the old code is wrong

Expect to find something. Keep it in the new version, write it down with its effect on the numbers in use ("with zeros kept, the third ward falls below the limit"), and tell the person first of all, because it may matter more than the tidying. The repair is a step of its own. Repaired on the way, it moves a printed number, and nobody can tell which edit did it.

Keeping the fault is for showing that the rewrite is faithful, and for numbers that have to stay as printed. It is not for new results. When the code is about to be used on new data, show first that it gives the old table with the fault in, then repair it, and make the new table with the repaired code. Say so in the first lines, and put the figure the old way beside it if somebody wants to compare. If you cannot tell which reading is right, ask, or give both and say which you hold for right.

If the new version is right and the old was wrong, that is a correction, and "the method has changed" hides it. Readers need: which number was printed, which is right, since when and for which cases it is wrong (only leap years, only winter), which sentences change and which still hold. Leave the printed table as it was, beside the new one, with a line that says why there are two. Before laying a new year beside an old table, make the old one again with the repaired code.

## 8. Afterwards

Keep the comparison as a test. With pytest-regressions, `dataframe_regression.check(table, default_tolerance=dict(rtol=1e-9, atol=0))` stores the table on the first run and compares from then on. Without the tolerance it lets a relative 1e-5 pass. `--force-regen` declares whatever comes out to be the new truth, so use it only when you can name every change. Alter one number and see the test fail once: a check on the sum with 1 % leeway passes with a whole branch missing.

Old results stay readable when the reader for their format, or a copy as plain CSV, stays too. Retire the old code when the new one has done a real job once, and keep the tag.

In the reply: what the person has to decide, then what was changed, what was compared on which inputs and how closely, what differs and why, and what was not compared.

Opened for this page: Feathers, "Characterization testing" (https://michaelfeathers.silvrback.com/characterization-testing). In part: Wilson et al. 2014, "Best practices for scientific computing" (https://doi.org/10.1371/journal.pbio.1001745), for the simple version as yardstick of the fast one and for measuring before speeding up; Baker et al. 2015 (https://doi.org/10.5194/gmd-8-2829-2015); Kanewala and Bieman 2014 on testing scientific software (https://arxiv.org/abs/1804.01954). The abstract only: Bhandari Neupane et al. 2019 (https://doi.org/10.1021/acs.orglett.9b03216).
