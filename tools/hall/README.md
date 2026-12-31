# Quizzes on Manly P. Hall's *The Secret Teachings of All Ages*

Questions and answers on Hall's survey of the Mysteries, their symbols and their heirs, one quiz
per chapter (the long introduction is two), and nine quizzes that show its pictures and ask what
they are, built into online Quiz samples in the group Manly P. Hall.

| Folder | Text |
|---|---|
| `sta` | Manly P. Hall, *The Secret Teachings of All Ages*, San Francisco, 1928: introduction, 46 chapters and conclusion |

The 1928 text and its pictures, J. Augustus Knapp's color plates among them, are in the public
domain in the United States. Later editions carry newer notes, prefaces and pictures that are not,
so only those of 1928 are used. Hall died in 1990 and Knapp in 1938, and most other countries count
from the author's death, so the cards are in our own words and the workbook does not carry Hall's
text to read.

## Files

- `hall.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`.
- `sta/book.json` names the workbook, the source and the tabs (each chapter's first line, the
  next one's, and how it opens, since a chapter's first letter is a picture).
- `sta/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `pictures.py` makes the picture quizzes: `fetch`, `extract`, `check`, `sheets`, `build` (see its
  docstring, and Pictures below). It needs Pillow and NumPy.
- `sta/pictures/N Name.tsv` is a picture quiz: picture, crop, places to blot out, answer, the text
  shown with the answer, hint. `corners.json` has the color plates' corners in their photographs.
- `cache/` (git-ignored) keeps archive.org's reading of the scan and the two scans with the
  pictures, fetched once.

## The text

- It is a machine's reading of a later re-typesetting of the 1928 book. Compared word by word with
  two copies of the sacred-texts.com transcription of the 1928 printing, it is the same text; only the
  lettering inside pictures differs. `hall.py` drops page heads and what the machine made of
  the letters in pictures, joins broken words, and mends the misreadings it makes again and
  again (rn read as m, æ as ce or se). Others remain, above all in names, Greek, Hebrew and
  figures: *Coelum* may be read *Ccelum*, 1 as l or I. A card has the name or figure as it is
  usually written, never the misreading; where the right one cannot be told, no card has it.
- `[Picture: TITLE] …` is a picture's caption, Hall's own words, often with facts the chapter
  lacks. It can have cards that need no picture to answer.
- A paragraph number counts the chapter's paragraphs from 1, captions among them. The numbers
  change if the reader in `hall.py` changes how it divides the text: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Whose claim it is.** Hall reports hundreds of authors, legends and secret traditions, and
  adds his own readings. A question says whose view it asks for when that matters: "in Hall's
  view", "Plutarch", "the Qabbalists", "according to Levi". The quiz asks what the book says; it
  doesn't settle whether Atlantis sank. A claim the scholarship of today rejects is asked as
  Hall's or his source's, never as plain fact.
- **Nothing is left out or put right** because it does not match history, science or another page
  of the book: a date, an age, a name or a number is asked as the account of whoever gives it, and
  where the book has two versions both are asked. Only what cannot be read, and what the machine
  misread, has no card. The figures were compared with two older copies of the text and agree with
  them, among them some that look like slips and are asked as they stand: Hadrian in Egypt in
  A.D. 24, a life of Apollonius "over 20 years" long, 300 trillion vibrations for extreme violet
  beside 450 for red, 32 constellations, the numbers 1 to 20 on the Sephirothic Tree.
- **Nothing is left out** for being sensitive, dated or offensive (sex and phallic symbolism,
  sacrifice, black magic, religions and peoples): it gets cards like anything else, in the
  book's terms, named as the book's.
- **A long quotation** gets cards on what it says, named for its author.
- **Tables and lists** (what planet rules what metal, which Sephirah is which) make good cards of
  one kind, but no more than about a dozen a tab.

## Pictures

- The engravings come from the scan whose text is read here (archive.org,
  `TheSecretTeachingsOfAllAgesManlyHall`), the color plates from photographs of a first edition
  (`secret-teachings-of-all-ages-original-first-edition-only-color-pictures-plates-manly-p.-hall`).
  Whoever uploaded the photographs put a Creative Commons license on them; a faithful copy of a flat
  picture in the public domain gets no copyright of its own in the United States (*Bridgeman v.
  Corel*, 1999).
- A picture's name is its page in the PDF and its number there (`e53-179`, an engraving; `p12-44`,
  a plate).
- The answer is the caption's own name for the picture, short enough to type; no other answer of
  the quiz may fit it too. The hint has no word of the answer. The text shown with the answer is a
  fact from the caption.
- A title printed in the picture gives the answer away: crop it off or blot it out, without cutting
  the drawing. Look at every picture again after (`pictures.py sheets`).
- Left out: tables, title pages, pictures that look too much like another, and those the scan
  spoiled.
- The app never enlarges a picture, and most of the scanned engravings are small, so `build` enlarges
  them to the width of a phone 1080 pixels wide (`ROOM` in `pictures.py`).
- A second reader looks at every picture beside its card and its caption.

Then `python3 -I tools/hall/hall.py build` and `pictures.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
