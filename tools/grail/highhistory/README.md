# Quizzes on *The High History of the Holy Graal*

Questions and answers on the Old French prose romance *Perlesvaus* of the early 1200s, in Sebastian
Evans's English translation of 1898: how Perceval's silence before the Grail brings the lands into
sorrow, and what Gawain, Lancelot, King Arthur and Perceval himself do until the Grail castle is won
back. Built into one online Quiz sample, `Grail 1225 High History.xlsx`, 34 quizzes, 1,754 cards.

## The text and its rights

Project Gutenberg's ebook 750, a proofread text of Evans's translation (1898). Evans died in 1909, so the
book is in the public domain. The cards are in our own words all the same, and the workbook does not
carry the text.

- **Read:** all 35 "branches" with their numbered titles, the author's conclusion, and Evans's own signed
  introduction, which comes last (quiz 34), asked as Evans's view.
- **Left out:** the endnotes to the introduction (editions and shelf marks; one of them has an addition by a
  later editor, dated 1908-9), the "selected bibliography" of modern books that Gutenberg's volunteer
  put before it, and Gutenberg's own pages.
- **Headings lost in the file:** Branch VI has no title 3 and Branch XX no title 4; their text is there, under
  the title before. In Branches XXIV and XXX the number XI stands twice, for XI and XII. Branch XXI, titles 8 and
  9, are missing in the French manuscript and were filled by Evans from the Welsh version, as he says.
- **The year in the file's name** is rough. Evans puts the romance shortly before 1220 (the chronicler Helinand
  speaks of it about then) and its patron, John of Neele, between 1214 and 1225.

## Files

- `../highhistory.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`.
- `book.json` names the workbook, the source and the tabs. A tab's `parts` are whole branches (`XI`), some of
  a branch's titles (`VI.0-9`; 0 is what stands before the first), `Introduction` or `Conclusion`. `tabs` says at the
  end whether anything is in no tab or in two.
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the text, fetched once.
- A paragraph number counts the tab's paragraphs from 1. A line of dialogue joins the paragraph before it, and a
  paragraph of several hundred words is cut at the ends of sentences (`SHORT`, `FULL`, `LONG` and `PIECE` in
  `highhistory.py`). The numbers change if those do: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and, since it is a romance:

- **Who and where.** The book is full of near-identical castles, hermits, knights and damsels, so a question names
  the knight and the place, the person or the occasion, and an unnamed person is described.
- **The mysteries closely:** the Grail and its changes, the chapel of King Fisherman, and what each thing stands for
  when a hermit, a priest or King Hermit explains an adventure.
- **Nothing is given away early.** A quiz uses only what the book has told by then.
- **Whose view it is.** What a hermit or a priest explains is asked as that speaker's; what the teller says is asked as
  the High History's, or as "Josephus" records it. Where other Grail romances tell it otherwise, the question says "in
  the High History".
- **Nothing is softened or put right.** The book's harshness about Jews, Saracens and the Old Law, its forced baptisms
  and its killings are asked in its own terms, and no card corrects it.
- **Names** stand as Evans has them (King Fisherman, Cardoil, Joseus), but in the usual English form where his is only a
  variant (Grail, Guinevere, Joseph of Arimathea). The cards are in modern English.
- **Read by others.** A second reader, who had not seen the writing, compared every card with its paragraphs; the cards
  that reader added or reworded went to a third.

Then `python3 -I tools/grail/highhistory.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).

## Where the book has two accounts, and its spellings

Both accounts are asked, each tied to its occasion or its speaker, and no card settles them:

| Quiz | The two accounts |
|---|---|
| 03 | the damsel's car holds 150 knights' heads at Arthur's court; 152 knights carry off a head each at the Black Hermit's castle |
| 15 | Gawain has met Perceval unknowing twice, as the teller counts, or three times, as he tells Perceval himself |
| 24 | one griffon under the castle, as a knight outside tells it, or two, as the daughter's messenger does |
| 25, 28 | Queen Jandree was blinded by her own gods, as her damsel tells it, or by God, as a knight at her border does |
| 28 | King Fisherman is the Widow Lady's cousin in Perceval's words to her, her brother in the rest of the book |

Evans's text spells some names in several ways; the cards take the commonest: Meliot (also Melior, Meilot), Clamados (Clamodos),
Galobrutus (Calobrutus), Par-lui-fet (Parluifet, Par-lui-fer). Perceval is Perlesvax where the text calls him so.
