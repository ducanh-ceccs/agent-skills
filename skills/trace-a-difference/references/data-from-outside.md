# Data from outside

For when a dataset comes in, when a paper or a repository goes out with it, or when somebody asks "may we use this?" or "will anyone get the same file later?". It goes wrong quietly at both ends. The file is not the one the article describes, or it goes out under a licence that nobody had the right to give.

Others do the technical side. The skill `nature-data`, if you have it, words the data availability statement and helps to choose the archive, for other publishers too. DataLad handles large data under version control, and K-Dense has a skill for it. This page has what they take for granted. It is a researcher's reading of the licence texts and no legal advice: where people's data, a contract or money is involved, the library or the legal office decides.

## Which file do you hold?

Three things describe a dataset, and they often speak of different versions: the header of the file, the page it was downloaded from, and the article. Begin with the file. Then ask of every statement in the article for which version, years and region it was made. How well version 1 agreed with measurements says nothing yet about version 3. When the file is younger than everything written about it, nobody has told you what was done to it in between. Say so and ask the maker. The method in the article is no stand-in. The other way round, that the page offers version 1.1 today does not show that the file on your disk is 1.1. When neither the header nor a note says it, the version is unknown, and it is written down as unknown.

Then ask how the numbers came to be: read off an instrument, reported by people, computed by a model, or filled in. Names such as "observed" or "historical" do not tell. Three cases are easily missed:

- **Gaps filled by the supplier.** The mark for them is a column of its own and gets lost at the first join. Keep it, and count the filled values where your conclusion rests, since the share in the whole file can look harmless.
- **A column merged from several offices.** It takes the first one that has a value. In one such file the order had been chosen to leave few gaps, and not by who measured best.
- **A model that has taken in observations,** such as a weather reanalysis or a map drawn between stations. It is often the best there is. Where there were no stations it is the model that speaks, so compare it with a measurement from your own place before calling it what happened there.

A rule that an office must report a figure, or a form with a column for it, shows that the figure should exist. It is not the figure.

## The same file in three years

An address is not enough. Portals correct past days, withdraw versions, change how they count, and move. The moment of fetching is the only cheap one, so keep the file as it came, compute from that copy, and let a second run use it or write a new dated one. With it go the release or version, the full query, the time and a checksum:

```bash
d=raw/$(date +%F); mkdir -p "$d" && curl -fsSL "$URL" -o "$d/counts.csv" &&
{ echo "# fetched $(date '+%F %T') from $URL"; (cd "$d" && sha256sum counts.csv); } > "$d/counts.csv.sha256"
```

| You have | Use | When the source has changed |
|---|---|---|
| a few files that a script fetches | `pooch.retrieve(url, known_hash="sha256:...")` | it stops with an error |
| data beside code in git | `dvc import-url URL` | your copy stays; `dvc update` takes the new one without a word, and only the checksum in the `.dvc` file shows it |
| many or large files | `datalad download-url` | your copy stays, with its address. In a dataset made with `-c text2git` a small text file goes into plain git and the address is not recorded, so write it into the message |

A file that came by mail or after a form has no address. Note who gave it, when, with which words about its use, and its original name. For a download link that expires, note the page it stood on. A list that names a path on somebody's machine is no copy. Let another person fetch the data once from your note alone.

## May it be used, and may it be passed on?

These are two questions, and "free", "public" and "open access" answer neither. Each layer has terms of its own: the article, the dataset in this version, single items in it, a figure, the program, and the file you made from it. The licence on the first page of an article is that of the article. For the data, read the page of the version you hold. A label on a hosting site is a hint: in an audit of 1,858 text datasets three such sites gave no licence for about seven in ten, and for 16 to 29 % one freer than the audit found (Longpre et al. 2023). No statement means that nobody has given permission, for code as well.

| You want to | Look for | Easily overlooked |
|---|---|---|
| compute with it and publish the result | "research only", "non-commercial" | work under contract may count as commercial |
| put the file into a public repository | the right to redistribute | "free for research" seldom includes it. Results from which the values cannot be recovered are often allowed, so read whether the terms say so |
| publish a changed version, such as cut, regridded or joined | ND: do not pass it on without asking. SA or ODbL: the licence comes along | the script, the address and the version can be published instead |
| show a map or chart made from it | the credit they ask for | under ODbL the picture may carry another licence, with a notice. If you altered the data for it, offer the altered data or the recipe as well (sections 4.3 and 4.6) |
| reprint a figure | the licence of that figure, which can differ from the article's | ND usually allows an unaltered excerpt, and not a translated or redrawn one |

**Share-alike is narrower than most people think.** The usual belief is that whatever touches OpenStreetMap has to become ODbL. By the foundation's own guideline a property that comes wholly from you, for all features of that kind in the area, stays yours even in the same table. Filling the gaps in one of *their* properties with your values does make a derived database, and then the whole of it follows. Two files with a common key, each under its own licence, are the easiest to explain.

**The place can matter.** In the European Union a collection can be protected although every single number in it is free; most other countries have no such right. Creative Commons licences before version 4 treat it differently. When something hangs on this, ask.

**For your own data** a licence settles copyright. It does not replace the consent of the people in it or the word of a partner, and copies that are out keep a licence you later regret.

## Before a repository becomes public

- **A licence for each file.** `uvx reuse@6.3.0 lint` names every file that has none, and a block for each data file in `REUSE.toml` answers it. It sees that a licence is stated, and not whether you may state it.
- **The history goes public too.** `git log --all --name-only --format= | sort -u` lists every file that was ever in it. One that was deleted is still there, and in other branches and copies. A fresh repository without the old history is usually simpler than rewriting, and rewriting does not reach the copies others hold.
- **A link to a repository is no archive.** Deposit a release and cite the DOI of that version, since the general one leads to the newest. Deposit what you made. For what you may not pass on, give the script, the address, version, query and checksum, so that somebody who gets the file from its maker can tell that it is the same.
- "Available on request" ages badly. Of the data behind 516 articles, the odds that they still existed fell by 17 % a year (Vines et al. 2014).

## Write it down once

One block for each dataset that a figure, a table or a decision rests on, beside the data. A file for a quick look can do without. What nobody recorded goes under "not known". A date, a version or a checksum that is worked out later so that no line stays empty is worse than the gap, and a paper promises only a script or a query that exists.

```
counts.csv     visitors by day and entrance, May to August 2024
made by        city museums; light barriers; gaps filled by the supplier, flag F (6 %, all at the garden door)
fetched        2025-06-03 by Ines, https://.../visits?from=2024-05-01&to=2024-08-31, no release number
checksum       sha256 4a15...
terms          "CC BY 4.0, credit City Museums", page "About the data", read 2025-06-03
done by us     two closed days taken out
may go out     yes, with the credit and a word on what we took out
not known      whether school groups are counted
```

`frictionless describe counts.csv` writes the columns and their types into a file that programs can read; source, licence and the meaning of a column are left to you. RO-Crate does the same for a whole package when an archive asks for it.

## A worked case (noise around schools, invented)

*Asked:* "Can the noise map go into our repository? It is open access."

*Opened:* the article says CC BY and describes version 1, computed from traffic counts of 2015. The header of the file says version 2, 2021. The download page of version 2 says: for research, please do not redistribute, contact us for other uses. The group had cut the map to 40 school yards and filled three yards by hand.

*Said:* "Not the map. CC BY is the licence of the article, and the page of version 2 asks for no redistribution. The mean for each school can go out if they agree that a mean is a result and not their map; I have drafted the mail. In the methods, please name version 2 and say that it is computed. The error of 3 dB in your draft was found for version 1. And three of the 40 yards are your own estimates, which the text does not mention yet."

Sources, opened for this page: CC BY, BY-SA and BY-NC-ND 4.0 (sections 2 to 4) and the Creative Commons pages on data and excerpts; ODbL 1.0; the OpenStreetMap Foundation's guidelines on collective databases and produced works; Hirth 2020, on the law behind data for energy models; the help pages of GitHub and Zenodo. Of Longpre et al. and Vines et al. the passages quoted here. `pooch`, `dvc`, `datalad`, `reuse` and `frictionless` were run on small cases on 29 December 2026; RO-Crate was only used to write one package.
