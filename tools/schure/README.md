# Quizzes on Édouard Schuré's *The Great Initiates*

Questions and answers on Schuré's "sketch of the secret history of religions": Rama, Krishna,
Hermes, Moses, Orpheus, Pythagoras, Plato and Jesus as the initiates of one hidden teaching. One
quiz per chapter, short chapters sharing one and long ones split, built into one online Quiz sample
in the group Schuré.

| Folder | Text | Quizzes | Cards |
|---|---|---|---|
| `initiates` | Édouard Schuré, *The Great Initiates* (*Les Grands Initiés*, 1889), translated by Fred Rothwell, two volumes: dedication, translator's preface, introduction and 44 chapters | 36 | 1,768 |

By book: introduction 61, Rama 146, Krishna 170, Hermes 134, Moses 206, Orpheus 148, Pythagoras 429,
Plato 141 (the Mysteries of Eleusis among them), Jesus 333.

## The edition and its rights

Rothwell's translation was first published in 1913 (volume 1's copyright page: "First Published
1913. Reprinted 1920, Reprinted 1922"). Both volumes are read in the printing of 1922: volume 1
(Rama to Orpheus) with the title page of David M'Kay, Philadelphia, volume 2 (Pythagoras to Jesus)
with that of William Rider & Son, London, both printed by Neill & Co., Edinburgh. A work published
before 1931 is in the public domain in the United States. Most other countries count from the deaths
of the author (1929) and the translator, so the cards are in our own words and the workbook does not
carry the text to read. The newer American translation (1961) is not used.

## Files

- `schure.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`, and `chapters`.
- `initiates/book.json` names the workbook, the two volumes with their scans, and the tabs: a tab's
  `chapter` is a number from `chapters` (0 is what stands before the first book) or several, numbered
  through; `from` and `to` take a part of a long chapter.
- `initiates/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the four texts, fetched once, and the text made from them.

## The text

- It is archive.org's machine reading of scans, two of each volume: `greatinitiatessk0001schu` and
  `bwb_W9-DDH-877` for volume 1, `bwb_W9-DDH-876_2` and `in.ernet.dli.2015.47944` for volume 2
  (printings of 1920 and 1922, the same type and the same lines). `schure.py` lays the two readings
  of each line side by side and takes, word by word, the one that makes sense; so passages that a
  former owner's underlining spoiled in one scan are whole. It then drops page heads, joins broken
  words and paragraphs, and mends the misreadings both scans share (`MISREAD`).
- Some misreadings remain, above all in italics, figures and foreign words, and Greek in the
  footnotes cannot be read. A card has the word as it is usually written; where the right one cannot
  be told, no card has it.
- `[Note: ...]` is a footnote, Schuré's own, after the paragraph that its page's end interrupts. It
  can have cards like any paragraph.
- A paragraph number counts a tab's paragraphs from 1 (in a split chapter, the chapter's). A very
  long paragraph is cut in parts of about 200 words. The numbers change if `schure.py` changes how
  it divides the text: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **History or Schuré's telling.** Much of the book is Schuré's own reconstruction, told as history:
  a druid Ram who leads the Aryans to India, Krishna's life, Moses as the Egyptian priest Osarsiph,
  Orpheus, the scenes of initiation. A question says so where it matters ("In Schuré's telling, ...",
  "in Schuré's account"); within a story whose hero is named it need not say it on every card. What a
  scholar of today rejects (dates, races, migrations, who wrote what) is asked as Schuré's, never as
  plain fact.
- **Whose view it is.** Schuré reports others (Fabre d'Olivet, Saint-Yves d'Alveydre, Renan, Strauss,
  the Church, the materialists), often in order to reject them: the question names the holder.
- **Nothing is left out** for being sensitive, dated or offensive: his theory of the four races, his
  remarks on blacks, Semites, women, Jews and the Church get cards like anything else, named as his.
- **Stories** get cards on who does what, where, to whom and why, on what is seen and said, on what
  Schuré says it means, and on the order of events.
- **Names** are Rothwell's (Devaki, Vasishta, Nichdali, Osarsiph, Aglaonice, Theoclea), plain letters
  for æ and œ, today's common spelling for names everybody knows (Caesar, Chaldean, Judea, Buddha).
- **Where the book differs from the usual account**, the card asks the book's, as Schuré's, and carries no
  correction. Only words that cannot be read for certain and changes the translation made stay out.

Every card was written by one reader and compared with its paragraph by a second, fresh one; the 193
cards that the second readers added or reworded were compared again by a third. For the
points of the last two sections, 33 cards were added and three reworded afterwards, and a fresh reader
compared them.

Then `python3 -I tools/schure/schure.py check initiates` and `build initiates`, and regenerate the
catalog (`apps/quiz/DESIGN.md`).

## Left out

- The table of contents and the publisher's pages. Nothing of Schuré's text is left out as a whole:
  every paragraph was read twice, and one without a card was judged an aside or covered by another.
- Names and words that neither scan reads clearly, and the Greek of the footnotes. In quiz 02 a
  footnote on the pictures of the four races runs into paragraphs 11 and 12, and no card uses it.

## Where the book differs from the usual account

From general knowledge, not looked up. The cards ask these as Schuré's account: the Sepher Yetzirah
by Simon ben Jochai; Pizarro among the Aztecs; the Voluspa as a prophetess; prayer personified as the
goddess Brahmanaspati; the Ramesseum at Memphis; Abraham's war on the kings of Sodom and Gomorrah; Jerome
on the secrets of Genesis; Manetho quoted by Philo; Phocaeans defending Delphi; the Colossus of Rhodes in
the time of Orpheus; the Ebro for the river of Orpheus; the yearly procession to Tempe; Pythagoras
persecuted in Sicily; Croton as a Dorian colony; Clement as Domitian's killer; Echetos at Marathon; the
Areopagus judging Socrates; Plato founding his school at fifty; Clement of Alexandria as a bishop;
Lake Maoris; the Pharisees serving Isaiah with their lips; the "den
of thieves" as Isaiah's words; Janneus and Varus at Golgotha; the five hundred brethren in Matthew and
Mark; Jesus saying that he will destroy the temple himself.

## Where the translation differs from the French

Looked up in archive.org's reading of two French printings (1912, `kpbc.umk.pl.Magazyn_284_08_HD_009_204571`,
and 1917, `lesgrandsinities`). The cards ask what Schuré wrote:

| Quiz, paragraph | Rothwell | Schuré |
|---|---|---|
| 4, 13 | prayer made to a goddess, Brahmanaspati | the Vedas make of prayer a goddess (*font de la prière une déesse*) |
| 12, 7 | an empire on the Euphrates and the Ganges | *de l'Euphrate et du Tigre* |
| 14, 4 | Moses invented four or five years later | *quatre ou cinq siècles plus tard* |
| 25, 127 | Swedenborg at the end of December | *vers la fin du mois de septembre* |
| 29, 56 | the pineapple in the cist of Eleusis | *la pomme de pin*, a pine cone |
| 31, 2 | sons dedicated to God called Nazarenes | *Nazariens*, Nazarites (Jesus is *le Nazaréen*) |
| 32, 41 | mists rising from the Red Sea | *de la mer Morte* |
| 33, 5 | the four final beatitudes | *les quatre vertus douloureuses* |
| 34, 3 | the Pharisees ejected from the pontificate | the Pharisees had driven the Sadducees out of it |
