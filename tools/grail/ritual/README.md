# Quizzes on Jessie L. Weston's *From Ritual to Romance*

Questions and answers on Weston's book of 1920, which looks for the origin of the Grail legend in the
fertility rites and Mysteries of the ancient world, built into the online Quiz sample `Grail 1920 Ritual to
Romance.xlsx`: 15 quizzes, 674 cards, about one for 90 words.

| Quiz | Chapter | Cards |
|---|---|---:|
| RTR 01 The Grail problem | Preface, I Introductory | 40 |
| RTR 02 The hero's task | II The Task of the Hero | 40 |
| RTR 03 Rig-Veda and the Grail | III The Freeing of the Waters | 31 |
| RTR 04 Tammuz and Adonis | IV | 53 |
| RTR 05 Nature rites to today | V Medieval and Modern Forms of Nature Ritual | 46 |
| RTR 06 The Grail symbols | VI The Symbols | 51 |
| RTR 07 The sword dance | VII | 53 |
| RTR 08 The medicine man | VIII | 34 |
| RTR 09 The King and his ailment | IX The Fisher King, ¶1-36 | 42 |
| RTR 10 The fish symbol | IX, from ¶37 | 50 |
| RTR 11 The mysteries | X The Secret of the Grail (1) | 43 |
| RTR 12 The Naassene Document | XI The Secret of the Grail (2) | 50 |
| RTR 13 Mithra and Attis | XII | 41 |
| RTR 14 The Perilous Chapel | XIII | 45 |
| RTR 15 Who made the Grail story | XIV The Author | 55 |

## The text and its rights

Project Gutenberg's ebook 4090, a proofread text. It names no edition and no year: the preface is dated Paris,
October 1919, and the book came out in 1920 (Cambridge University Press; from general knowledge, not looked up).
Printed before 1931, it is in the public domain in the United States. The cards are in our own words, and the
workbook does not carry the text.

- **Read:** the preface, the fourteen chapters, and those of Weston's notes that say more than where a quotation
  comes from (25 words or more): each stands after the paragraph that cites it, as `[Weston's note 9]`.
- **Left out:** the two mottoes, the table of contents, her bare references, and Gutenberg's own pages. At one
  place Gutenberg gives an English translation for Weston's Greek; its remark saying so is dropped.
- **Her quotations** in Old French, German and Latin stand in the text untranslated. A card asks what one says
  only where its sense is certain, mostly from her own words around it.

## Files

- `../ritual.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its docstring). It uses
  what `../malory.py` shares.
- `book.json` names the workbook, the source and the tabs; chapter IX is two tabs, numbered through, by `from` and `to`.
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the text, fetched once.
- A paragraph number counts the tab's paragraphs from 1, notes among them; a block of at most 25 words joins the
  paragraph before it, and a paragraph of over 220 words is cut at the ends of sentences. The numbers change if
  that does: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and, since this book argues a case:

- **Her thesis is asked as hers** ("for Weston", "in Weston's argument"), step by step, with the evidence and the
  objections she meets.
- **Whose view it is.** She quotes, builds on and disputes many scholars (Frazer, von Schroeder, Harrison, Cumont, Mead,
  Nutt, Nitze, Ridgeway and others): the question names the one who holds the view.
- **Which romance.** The versions of the Grail story differ, and her argument rests on how: the question says whether
  it is the prose *Perceval*, Chretien's, *Perlesvaus*, *Parzival*, *Diu Crone*, the *Queste* or another.
- **Accents** are left off, so that answers can be typed (Chretien, Diu Crone, Rishyacringa).
- **Nothing is left out** for being sensitive: the fertility rites, the sexual meaning of Lance and Cup, and the rape of
  the maidens in the *Elucidation* have cards.
- **Read by others.** A second reader, who had not seen the writing, compared every card with its paragraphs and
  added over a hundred; a third read the 149 cards that reader had added or changed, and mended 8.

Then `python3 -I tools/grail/ritual.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).

## Where the book differs from the usual account

The cards ask these points as Weston or her source gives them, and carry no correction. The usual account is from
general knowledge, not looked up.

| Quiz | In the book | Usually |
|---|---|---|
| 01 | Osiris is a culture hero rather than a god of vegetation | a god of vegetation and the dead |
| 06 | the Tarot's Lance answers to Diamonds, its Dish to Clubs | the wands to Clubs, the coins to Diamonds |
| 06 | the Gipsies brought the Tarot to Europe, perhaps from Egypt (a tradition she reports) | a card game made in Italy in the fifteenth century |
| 07 | Mars began as a god of growth and spring | a god of war, whose early nature is disputed |
| 07 | sword dances, morris dances and mumming plays are survivals of fertility rites | recorded only from the late Middle Ages on; the descent is now doubted |
| 11, 12 | the Grail story goes back to a rite of initiation really performed | a literary invention of the twelfth century, with Celtic and Christian sources |
| 14 | the squire's death in the chapel of Saint Austin reports a real test of initiation | a miracle tale |
| 15 | Bledri ap Cadivor may be Bleheris, the maker of the Grail tradition | the two are thought by many to be one man; the rest is conjecture |

Misprints are not taught: "Dionysus of Halicarnassus" is Dionysius on the card, the feast "Hilario" is Hilaria.
