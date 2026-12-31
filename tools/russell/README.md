# Quizzes on Walter Russell's *The Universal One*

Questions and answers on the first and only volume of Walter Russell's account of a universe
that is Mind, light and motion, short chapters together and long ones divided, built into an
online Quiz sample in the group Walter Russell.

| Folder | Text |
|---|---|
| `universal` | Walter Russell, *The Universal One*, volume 1, copyright 1926: prelude, book I (19 chapters) and book II (28 chapters, with the new laws and principles): 34 quizzes, 1,063 cards |

## The edition and the rights

- The text is archive.org's reading of a copy (`the-universal-one-1926-walter-russell`) of the 1974
  printing by the University of Science and Philosophy. Its copyright page gives 1926 for the book;
  its preface says the book was first published in 1927 and is reprinted "in its original form". Either
  year is before 1931, so the 1926 text is in the public domain in the United States.
- **Left out as later than the book**: the preface signed "Lao Russell (1974 printing)" with its
  special notation (pages 5 to 7), and the pages on the University of Science and Philosophy and its
  books (317 to 320). The prelude, all 47 chapters and the list of laws are the book's own:
  they call Neptune "our last known planet" (Pluto was found in 1930), date nothing later than the
  1904 table of the elements, know no neutron or fission, and carry no note by a later hand.
- **What stands between us and 1926.** By the notes left in it, the file on archive.org is not a
  photograph of the 1974 pages but a copy someone typed from them, with the charts pasted in; the
  pages themselves have not been looked at. The typist marked seven places as unreadable (in the
  quizzes 20, 22, 23 and 31); the reader shows them as `[words lost in the copy]`, and no card rests
  on them. No copy of the 1926 printing was at hand to compare word by word: that the 1974 printing
  repeats it is the publisher's statement, and it fits everything in the text.
- Russell died in 1963, and most other countries count from the author's death, so the cards are in
  our own words and the workbook does not carry his text to read.

## Files

- `russell.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`, and `same`, which lists cards of
  two quizzes that ask nearly the same.
- `universal/book.json` names the workbook, the source, the pages that are charts or tables, and
  the tabs with their first and last page.
- `universal/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps archive.org's reading, fetched once.

## The text

- The scan reads c as e and L or F as E all through the book (*eleetrie*, *Eove*). `russell.py` puts
  that right from the book's own words, with a short list for the rest. A few misreadings remain. A
  card has the word or figure as it should be, never the misreading; where that cannot be told, no
  card has it.
- The charts are drawings with lettering the scan mostly could not read. Only their captions and
  the passages that came through whole are here, marked `[Chart, page 24]`; the tables of elements
  are given as read, `[Table, page 131]`. Nothing is taught from a chart that cannot be read for
  certain in the text; the charts themselves have not been looked at.
- A paragraph number counts the tab's paragraphs from 1. The numbers change if the reader in
  `russell.py` changes how it divides the text: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **His physics is his own**, and most of it contradicts accepted science. Every question names
  Russell ("For Russell, ...", "In Russell's system, ..."), so that nobody learns it as established
  fact; `check` reports one that does not. That is a label, not a judgment: nothing is left out for
  being wrong, and no card argues with him.
- **He repeats himself**: a point is asked once in the whole book, in the chapter that is about it.
  Other tabs ask only what they add to it.
- **Opposites.** Nearly every sentence has a twin with electric and magnetic, plus and minus,
  contraction and expansion, rising and falling exchanged. A question says enough to fit only one of
  the two.
- **Views he rejects** (Newton's laws, the eighth group of the periodic table, "man's concept" of life
  or matter) are asked as those, never as his.

Every card was compared with its paragraphs by a second reader, who had not seen the writing, and
every card added or rewritten later by a third.

Then `python3 -I tools/russell/russell.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).

## Where the book differs from the usual account

These are asked as Russell's own account, and no card corrects them. Where he gives two versions,
both are asked, each named by its chapter or its context. (From general knowledge, not looked up.)

- **Law 64**, "the greater the pressure of expansion, the less the volume", which chapters X and XXV
  give too, beside the iron of chapter X whose volume expansion pressure increases enormously.
- **A lowered potential** lessens a planet's ability to repel and, in the next sentence, increases that
  of all mass (chapter XV). A slower rotation increases it (chapter XII).
- **Rigid masses** turn lost rotation into revolution, and charging bodies turn their speed-time in
  revolution into power-time in rotation (chapter XX).
- **Octaves and potential**: the first six octaves are low in potential (chapter XXVII), and the lower
  the octave, the higher the potential (law 196).
- **Figures in two versions**: light at 186,400 miles a second (the process of thinking, the chart of
  the tenth octave) and at 186,330 (time); emanations of radium near 186,000 (pressures) and about
  180,000 (ionization); Mercury at thirty miles a second (attraction) and at twenty-nine (mechanics);
  the sun's inhalation of five and a half years and of five; mid-tones from the seventh octave (the
  table) and from the sixth and seventh (tone).
- **Others**: Copernicus with the earth at the center; lithium as a gas beside fluorine; bromide as
  the element that takes sodium from iodine; hydron, which lifts eight times as much as helium and
  twice as much as hydrogen; iron that melts at 2° on Jupiter; Venus circling the sun more than
  twice a year; a day on Mercury of 800,800 of ours; Argo as a star.
- **Still without a card**, because the words cannot be read for certain: the sentences broken by
  `[words lost in the copy]`, the name of element 402+, and most names in the tables of the first three
  octaves, which are read only once.
