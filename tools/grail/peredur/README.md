# Quizzes on *Peredur the Son of Evrawc*

Questions and answers on the Welsh tale of Peredur, the Perceval of the Mabinogion, in Lady Charlotte Guest's
translation. Its hero sees a bleeding spear and a severed head on a salver, and no Grail. Built into the online
Quiz sample `Grail 1300 Peredur.xlsx`: 4 quizzes, 179 cards, about one for 96 words.

| Quiz | Paragraphs | Cards |
|---|---|---:|
| PER 01 The mother's son | 1-33 | 46 |
| PER 02 The grey man's valley | 34-72 | 48 |
| PER 03 The Mound of Mourning | 73-99 | 42 |
| PER 04 The Castle of Wonders | 100-127 | 43 |

## The text and its rights

Project Gutenberg's ebook 5160, *The Mabinogion*, translated by Lady Charlotte Guest, a proofread text. Its introduction
is signed C. E. G., Dowlais, August 29th, 1848; the translation came out from 1838 to 1849, and Guest died in 1895 (from
general knowledge, not looked up), so it is in the public domain everywhere. The cards are in our own words all
the same, and the workbook does not carry the text.

- **Read:** the whole tale, from Earl Evrawc's death to the Castle of Wonders.
- **Left out:** the other tales, and Guest's introduction to all of them. She says there that *Peredur* is of the later
  class of the tales, full of Norman customs, which she thinks went abroad from Wales and were brought back. This
  ebook does not have her notes to the tales.
- **The year** in the workbook's name is a rough one for the Welsh text: Guest's introduction puts the Red Book of
  Hergest, which has the tale, in the fourteenth century.

## Files

- `../peredur.py` reads the tale; its commands are those of `tools/steiner/quiz.py` (see its docstring). It uses what
  `../malory.py` shares.
- `book.json` names the workbook, the source and the tabs, each with the paragraphs it covers (`from`, `to`).
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the text, fetched once.
- Paragraph numbers run through the whole tale. Guest's text has very few paragraphs, so a long one is cut at the
  ends of sentences into pieces of about 130 words (`LONG` and `PIECE` in `malory.py`). The numbers change if that
  does: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **The tale's own version.** The questions never say Grail: they ask of the salver, the head and the spear as the tale
  has them.
- **Who is meant.** Few of Peredur's opponents, hosts and ladies have names, and two are his uncles: the question says
  which black man, which castle or which lady it means.
- **Two accounts are both asked,** each named: who carried the spear and the head, as Peredur sees it and as the
  yellow-haired youth tells it at the end.
- **Nothing is given away early:** what the end explains has its cards only in the last quiz.
- **Names** as Guest spells them: Gwalchmai, Kai, Owain, Gwenhwyvar, Caerlleon.
- **Read by others.** A second reader, who had not seen the writing, compared every card with its paragraphs; the
  cards that reader added or changed went to a third.

Then `python3 -I tools/grail/peredur.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).

## Where the tale differs from the other Grail stories

The cards ask these points as the tale gives them. The other versions are from general knowledge, not looked up.

| Quiz | In *Peredur* | In Chretien and Wolfram |
|---|---|---|
| 01 | a bleeding spear, and a man's head in blood on a salver | a bleeding lance and the Grail |
| 01 | Peredur meets two uncles, both his mother's brothers, one after the other | the Fisher King and the hermit |
| 02 | the sorceresses of Gloucester teach him chivalry and the use of arms | an old knight, Gornemant or Gurnemanz, does |
| 04 | the unasked question is about the streaming spear and the other wonders | whom the Grail serves, or what ails the king |
| 04 | the quest ends in vengeance on the sorceresses, for a cousin killed and an uncle lamed | in the king's healing (Wolfram) |
