# Quizzes on Manly P. Hall's early books

Questions and answers on four books by Manly P. Hall, built into online Quiz samples in the group
Manly P. Hall: *The Secret Teachings of All Ages*, his survey of the Mysteries, their symbols and
their heirs, one quiz per chapter (the long introduction is two), with nine quizzes that show its
pictures and ask what they are; and three others, described under The other three books.

| Folder | Text | Quizzes | Cards |
|---|---|---|---|
| `flame` | *The Initiates of the Flame*, Los Angeles, 1922: introduction, foreword and seven chapters | 4 | 160 |
| `keys` | *The Lost Keys of Masonry*, Los Angeles, 1923, second edition of 1924: proem, introduction, five chapters and the pieces around them | 9 | 300 |
| `sta` | *The Secret Teachings of All Ages*, San Francisco, 1928: introduction, 46 chapters and conclusion | 49, and 9 of pictures | 2,939, and 240 of pictures |
| `lectures` | *Lectures on Ancient Philosophy*, Los Angeles, 1929: preface and twenty chapters | 40 | 1,559 |

All four were printed in the United States before 1931 and are in the public domain there, the
pictures of 1928, J. Augustus Knapp's color plates among them, included. Later editions carry newer
notes, prefaces and pictures that are not, so only early printings are used. Hall died in 1990 and
Knapp in 1938, and most other countries count from the author's death, so the cards are in our own
words and the workbooks do not carry Hall's text to read.

## Files

- `hall.py` reads the books; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`.
- `sta/book.json` names the workbook, the source and the tabs (each chapter's first line, the
  next one's, and how it opens, since a chapter's first letter is a picture).
- `flame/book.json`, `keys/book.json` and `lectures/book.json` give each chapter as a list of
  stretches of the text instead: the line each starts after, the line it stops before, its title, and
  whether it is a picture's caption. A tab names its chapter, and a part of it with `from` and `to`.
  `heads` are the titles over the pages, which are dropped; `misread` is what the scan misreads.
- `<book>/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `pictures.py` makes the picture quizzes: `fetch`, `extract`, `check`, `sheets`, `build` (see its
  docstring, and Pictures below). It needs Pillow and NumPy.
- `sta/pictures/N Name.tsv` is a picture quiz: picture, crop, places to blot out, answer, the text
  shown with the answer, hint. `corners.json` has the color plates' corners in their photographs.
- `cache/` (git-ignored) keeps the texts (archive.org's readings of scans, Project Gutenberg's
  *Initiates*) and the two scans with the pictures, fetched once.

## The text of the *Secret Teachings*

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

## The other three books

- ***The Initiates of the Flame*.** Project Gutenberg's proofread text (ebook 55687) of the
  numbered Special Student's Edition, copyrighted October 1922. The seven chapters are short and share
  four quizzes, the introduction and the foreword with the first. Its pictures' captions are
  Hall's and have cards that need no picture.
- ***The Lost Keys of Masonry*.** Archive.org's reading of the second edition
  (`The.Lost.Keys.Of.Masonry.Manly.P.Hall.1923`), whose title page says 1924 and whose copyright
  notice says 1923 and 1924. The list of books bound in at its end names the *Lectures*, so this
  copy was sold in 1929 or later; the list is left out. Compared with a reading of the first edition
  (March 1923, a thousand copies,
  `the-lost-keys-of-masonry-manly-p.-hall-1923-halls-first-edition-of-his-first-book`), the
  prologue, the five chapters, the epilogue, the proem and the second half of the introduction are
  the same text. New in 1924 are the introduction's first half (tab 01, from ¶18), the Emerald
  Tablet, the one-page pieces between the chapters, the Robe of Blue and Gold and the footnotes.
  Later editions, *The Lost Keys of Freemasonry*, move the pieces about and add a publisher's
  foreword and more; nothing is taken from them. The proem is by Reynold E. Blight, and its cards
  name him. The introduction is two quizzes; the short pieces between the chapters go with the next
  one.
- ***Lectures on Ancient Philosophy*.** Archive.org's reading of a copy whose title page says First
  edition and copyrighted June 1, 1929 (`bwb_Y0-CIN-336`). Two others that say 1929
  (`manlyp.halllecturesonancientphilosophy1929_201909` and `ManlyP.HallLecturesOnAncientPhilosophy1929`)
  are a much later reprint by Jeremy P. Tarcher/Penguin, with a new preface and small changes all
  through the text. That reprint was used only to make out letters the scan of the first edition
  garbles, never for its words. Every
  chapter is about 8,300 words, so each is two quizzes, `a` and `b`; the preface and the
  passage of Plotinus before Chapter 1 go with its first. The index is left out, and the captions of
  three drawings that the scan spoiled (after Chapters 4, 7 and 17).

## Where the books differ from the usual account

Points of the three other books that a reader may know otherwise, from general knowledge and not looked up. The
cards ask them as the book gives them.

- ***Initiates*:** Mount Salvart (usually Montsalvat), Befrost (Bifrost), the Assirs (Aesir) and the Shushuma
  (Sushumna); hydrogen, nitrogen, oxygen and carbon beside earth, water, fire and air; Pharaoh as the
  Egyptian word for king. The marriage of sun and moon joins heart and mind in a picture's caption
  (tab 02, ¶23), and body and spirit in the text (¶25): both are asked.
- ***Lost Keys*:** the prisoner of Shiloah (Byron's is of Chillon); Mt. Tabor reflected in the Dead Sea.
- ***Lectures*:** St. Simeon's thirty years on the pillar (7); 888 as the number of *Christos* (7); Kala
  beside the Orphic Cronus, and the length of Brahma's life (10); pyramids begun at the top, from Herodotus
  (11); Plutarch among the early Gnostic Fathers, and Socrates the great Skeptic (12); the Protogonas (13);
  Pythagoras citing Empedocles, and Plato five hundred years without an interpreter until Proclus (14);
  Athena on the globe of the Olympian Zeus (16); Christna in the Vamuna avatar (17); Plotinus's six unions
  with God, from Blavatsky, and Dasaratha a Brahmin king (18); More's *Utopia* among the books of 1600 to
  1800, the Pillars of Galen and Avicenna, Franz Joseph of Transylvania, and *Long-Livers* published in
  1772 (19); the worship of the imminent (20). The hand postures are *mutras* (5).
- **Not asked:** John iv:6 for the verse on the way, the truth and the life (7 ¶28), a bare reference.
  *Thomas Payne* (5 ¶26) and *Heraclites* (18 ¶2) are spelled Paine and Heraclitus on the cards, the second as
  Chapter 9 has it.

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
- **Nothing is left out or put right** because it differs from history, science, another book or what a
  writer remembers: this is esoteric material, and the quiz asks for Hall's account, named as his or his
  source's. Where a book gives two versions, both are asked, each named. No card carries a correction.
  Only what cannot be read for certain stays out.
- **A letter a keyboard lacks** (æ, œ) stays out of answers, since the app would not accept *ae* for
  it. Two answers in `sta` still have one (tabs 41 and 42).
- **Three pairs of eyes.** A second reader, who has not seen the writing, compares every card with its
  paragraphs and every question with all the answers of its quiz. The cards that reader adds, or
  whose answer changes, go to a third. In the *Lost Keys*, 11 of the 72 cards a second reader had
  added or given a new answer fitted two answers or gave their own away.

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

Then `python3 -I tools/hall/hall.py build` (all four books, or name some) and `pictures.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
