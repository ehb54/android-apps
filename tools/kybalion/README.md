# Quizzes on *The Kybalion*

Questions and answers on *The Kybalion: A Study of the Hermetic Philosophy of Ancient Egypt and
Greece* by "Three Initiates", ten quizzes on its introduction and fifteen chapters, built into an
online Quiz sample in the group Three Initiates.

| Folder | Text | Quizzes | Cards |
|---|---|---|---|
| `kybalion` | "Three Initiates", *The Kybalion*, Chicago, The Yogi Publication Society, 1908 | 10 | 286 |

- **Rights.** Published in Chicago in 1908, so in the public domain in the United States. The cards are
  in our own words, and the workbook does not carry the text to read.
- **Source.** Project Gutenberg's ebook 14209, which was made from a later printing (its title page says
  1912). Compared word by word with archive.org's reading of a copy of 1908
  (`kybalionastudyh00unkngoog`), it is the same text but for slips of typing, spellings and a few single
  words ("biggest ideas" is "highest ideas" in 1908), none of which a card turns on. Nothing of the book
  is left out but the title page, the dedication and the contents.
- **Who wrote it** is disputed, so the cards name no one: "the Three Initiates" are its authors, "the
  Kybalion" is the old collection of axioms they quote, and the book.

## Files

- `kybalion.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its docstring):
  `tabs`, `outline`, `read`, `check`, `review`, `build`. `tools/besant` uses it too.
- `kybalion/book.json` names the workbook, the ebook and the tabs, each one or more chapters; short
  chapters share a tab, since Pick needs some twenty cards.
- `kybalion/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer,
  numbered from 1 in each tab. An axiom quoted from the Kybalion is a paragraph of its own.
- `cache/` (git-ignored) keeps the ebook, fetched once.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Once each.** The book goes through its seven principles again and again. A point is asked once in
  the whole workbook, in the quiz where it is treated fully; "Seven Principles" asks what each one is.
- **Whose claim it is.** The quiz asks what the book says. Its history (Hermes as Abraham's teacher) and
  its science (corpuscles, the ether, what each rate of vibration becomes) are the Three Initiates', and
  the questions say so.
- **Read twice.** A second reader who had not seen the writing compared every card with the text.

## Where the book differs from the usual account

From general knowledge, not looked up. The cards ask the Three Initiates' account and carry no
correction of ours: Hermes Trismegistus as a man who lived in Abraham's time and, by some Jewish
traditions, taught him; Egypt as the source of the hidden wisdom of the other nations; Herbert Spencer as
Heraclitus come again.

Misprints are not asked: "Medea" for Media and "Involuntary stage" for the stage of Involution, both in
the printing of 1908 too; "Imminent" for immanent (the scan of 1908 cannot be read for certain there);
and "Sanoni" for *Zanoni*, in the ebook only.

Then `python3 -I tools/kybalion/kybalion.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
