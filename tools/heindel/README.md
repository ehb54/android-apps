# Quizzes on Max Heindel's *The Rosicrucian Cosmo-Conception*

Questions and answers on Heindel's survey of the visible and invisible Worlds, the makeup of man,
evolution through the seven Periods, Christ's mission and the path of training, one quiz per
chapter (short chapters share one, long ones are split), built into an online Quiz sample in the
group Heindel.

| Folder | Text | Quizzes | Cards |
|---|---|---|---|
| `cosmo` | Max Heindel, *The Rosicrucian Cosmo-Conception, or Christian Occult Science*, first edition, Seattle and Chicago, 1909: foreword, introduction and 19 chapters | 33 (`RCC 01` to `RCC 33`) | 1,603 |

The first edition's title page has "Copyright 1909 by Max Heindel", so its text is in the public
domain in the United States. Heindel died in 1919, more than seventy years ago. The cards are in our
own words all the same, and the workbook does not carry his text to read.

## Files

- `heindel.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`, and `mended`.
- `cosmo/book.json` names the workbook, the scans, the lines where each chapter begins and ends,
  the charts to cut out, and the tabs.
- `cosmo/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps archive.org's readings of the scans, fetched once, and the chapters
  made from them.

## The text

- It is a machine's reading of a scan of the first edition (archive.org, `rosicruciancos00hein`).
  Compared word by word with scans of the second edition (1910) and the third (1911, "revised,
  enlarged and indexed"), it is complete, and the later ones differ in few places.
- Where the scan has a word no other printing has, `heindel.py` takes the word the 1910 and 1911
  scans have in the same place; `mended` lists every such change. One page (494, on
  contemplation) the scan spoiled, and it comes from the 1911 printing, where the wording is the
  same as in 1910. Small misreadings remain ("C3clic" is Cyclic, "Bay." heads a column of days).
  A card has the word as it is meant; where that cannot be told, no card has it.
- **Left out:** the index, what later editions added, and the charts, which exist only as
  drawings the scan could not read, with the table of food values (its columns are scrambled).
  What the text says about a chart can have cards. The short tables in the text (the days of the
  week, the twelve Hierarchies, the consciousness of the Periods, the animal kingdom) can too.
- A paragraph number counts the chapter's paragraphs from 1. The numbers change if `heindel.py`
  changes how it divides the text: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Near relatives.** Seven Worlds with seven Regions each, four or seven vehicles, seven Periods
  of seven Revolutions round seven Globes, Epochs, races and Hierarchies: a question says enough
  that only one answer of its quiz fits. An answer that is a member of a series is used once.
- **The numbers of the Worlds.** The list in Chapter I counts the Worlds from the densest up (the
  World of God is the seventh); from 1910 on it counts from the World of God down. Cards call them
  by name, or the highest and the densest, not by number.
- **Whose claim it is.** The book states its teaching as fact. A question on a claim that
  scholarship or medicine does not share names whose it is: "in Heindel's account", "Heindel
  says". Heindel names Steiner as a source and differs from him in places; the cards give
  Heindel's version as his and do not mend it from Steiner's.
- **Nothing is left out** for being sensitive, dated or offensive (races and their rank, sex,
  disease, alcohol, diet, Jews): it gets cards like anything else, in the book's terms, named as
  the book's.
- **Nothing is put right.** The cards ask Heindel's account, also where it differs from the usual
  one (below). No card has a correction of ours. Left out are only words that cannot be read for
  certain, and misprints and misreadings.
- Quotations (the Bible, Goethe, Lowell, Holmes and others) are named for their author.
- Every card was written by one reader and compared with its paragraph by a second; the cards a
  second reader added were compared by a third.

## Where the book differs from the usual account

The usual account is given from general knowledge, not looked up. The cards ask the book's.

- Plants are made on the fourth day of Creation (`RCC 21`; Genesis 1 has them on the third).
- The Bible (`RCC 11`, `20` to `22`): "Know ye not that ye are Gods?" is Paul's (usually Psalm 82
  and John 10), and so is the letter to the Hebrews (its author is usually called unknown); the
  Hebrew word in Leviticus 17 is *neshamah* (usually *nephesh*); Luther translated from Latin
  only; the Talmud gave the first text like that of today; three of the King James translators
  knew Hebrew.
- Comenius was the first to use the word Gas, in 1633 (`RCC 16`; usually van Helmont).
- Moons and planets (`RCC 16`, `32`): Uranus has one satellite, Saturn eight, Jupiter four; Barnard
  discovered a planet beyond Neptune in 1892; Tycho Brahe kept to the Ptolemaic theory.
- The "dark ages" last 1,600 years, and Professor Thomson "discovered" the atomistic theory in
  1897 (`RCC 32`).
- Food (`RCC 29`): phosphorus is in the brain alone, and 1,000 parts of parsnip leaves have 1,784
  parts of phosphoric acid.
- Attraction is the centrifugal force and Repulsion the centripetal one (`RCC 06`). The printings of
  1909 to 1911 agree; a printing of 1920 has Attraction as centripetal.

**Two versions in the book**, both asked, each named by its place:

- The germ of mind was given in the fourth Epoch (Chapter X, `RCC 15`), or to most of the
  pioneers in the Lemurian Epoch, the third (Chapter XII, `RCC 17`).
- The Lucifer Spirits opened man's eyes in the Atlantean Epoch (the section on Epigenesis,
  `RCC 22`), or in the Lemurian Epoch (the section on the Fall of Man, `RCC 23`).

**A misprint, not the author's:** the first edition's scan has 4,050 calories for moderately light
work; every later printing we read, from 1910 on, has 3,050, and so does the card.

Then `python3 -I tools/heindel/heindel.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
