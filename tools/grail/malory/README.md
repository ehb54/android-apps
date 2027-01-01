# Quizzes on Malory's quest of the Sangreal

Questions and answers on Books XIII to XVII of Sir Thomas Malory's *Le Morte d'Arthur*: how Galahad comes to
Arthur's court, how the knights of the Round Table vow to seek the Sangreal, and what becomes of Galahad,
Percivale, Bors, Launcelot, Gawaine and Ector in the quest. Built into the online Quiz sample `Grail 1485
Malory's Grail Quest.xlsx`: 12 quizzes, 580 cards, about one for 78 words.

| Quiz | Chapters | Cards |
|---|---|---:|
| MGQ 01 Galahad comes to court | XIII, I to VIII | 51 |
| MGQ 02 The shield and the tomb | XIII, IX to XVI | 53 |
| MGQ 03 Launcelot at the cross | XIII, XVII to XIV, III | 47 |
| MGQ 04 Percivale's temptation | XIV, IV to X | 50 |
| MGQ 05 Launcelot's penance | XV, I to VI | 45 |
| MGQ 06 Gawaine and Ector | XVI, I to V | 39 |
| MGQ 07 Bors's choices | XVI, VI to XI | 45 |
| MGQ 08 Bors and Lionel | XVI, XII to XVII | 50 |
| MGQ 09 The ship and the sword | XVII, I to VII | 55 |
| MGQ 10 Percivale's sister | XVII, VIII to XII | 42 |
| MGQ 11 Launcelot at sea | XVII, XIII to XVII | 47 |
| MGQ 12 The end of the quest | XVII, XVIII to XXIII | 55 |

## The text and its rights

Project Gutenberg's ebook 1252, the second of its two volumes of *Le Morte d'Arthur*: Caxton's text in modern
spelling, with his division into twenty-one books and his chapter titles. Caxton's own closing lines stand in it: Malory
ended the book in the ninth year of King Edward IV (1469-70), and Caxton finished printing it at Westminster on the
last day of July 1485. The ebook does not say whose modern edition it copies; from general knowledge (not looked up)
it is A. W. Pollard's of 1903. The text is in the public domain; the cards are in our own words all the same, and the
workbook does not carry it.

- **Read:** all seventy-six chapters of Books XIII to XVII.
- **Left out:** the other books, the glossary at the end, and Gutenberg's own pages. The chapter titles are
  shown as headings and are not numbered.

## Files

- `../malory.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its docstring). `../ritual.py`
  and `../peredur.py` use what it shares.
- `book.json` names the workbook, the source and the tabs: a tab's `parts` are its chapters (`13.IV` is Book XIII,
  chapter 4).
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the text, fetched once.
- A paragraph number counts the tab's paragraphs from 1. Malory's are long: one of over 220 words is cut at the ends
  of sentences into pieces of about 130 (`LONG` and `PIECE` in `malory.py`). The numbers change if that does: check
  every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and, since this is a story full of dreams:

- **The story in the order it comes, and its meaning as much again:** what a hermit, a recluse, a voice or a
  good man says a dream, a beast, a color or an adventure signifies, and why a knight does well or badly in the quest.
  The question names the one who explains.
- **Two accounts are both asked,** each named: the bird of Bors's dream for the man in black and for the Abbot,
  Launcelot's side in the tournament as he and as the recluse see it, Evelake's conversion at the White Abbey and at the
  monastery.
- **Nothing is given away early,** in a card or in a quiz's name: a figure is called what the chapter calls it until the
  chapter says who it is.
- **Whom a question means.** Knights meet many hermits, castles and gentlewomen; the question says which.
- **Malory's words** are put in modern English; his names stay as the text spells them (Launcelot, Percivale, Gawaine,
  Guenever, Sangreal, Carbonek).
- **Read by others.** A second reader, who had not seen the writing, compared every card with its paragraphs; the
  cards that reader added or changed went to a third.

Then `python3 -I tools/grail/malory.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).

## Where the book differs from the usual account

The cards ask these points as Malory tells them, and carry no correction. What others tell is from general
knowledge, not looked up.

| Quiz | In Malory's quest | Elsewhere |
|---|---|---|
| 01 | Guenever counts Launcelot and Galahad in the eighth and the ninth degree from Christ | Christ has no descendants |
| 01, 09 | King Pelles bears the wound of the dolorous stroke (01), or was wounded for drawing the sword on the ship (09) | in Malory's Book II, Balin wounds King Pellam |
| 02 | at the Castle of Maidens the knights do homage to "the king's daughter" | the same chapter calls its lord a duke |
| 09 | the dolorous stroke is the one with which King Hurlame slew King Labor | Balin's, in Book II |
| 09 | Abel is begotten, and killed by Cain, under the tree that Eve planted | not in Genesis |
| 12 | the Sangreal is the dish from which Christ ate the lamb on Maundy Thursday | a cup, in most later tellings |
| 12 | the Maimed King healed at Carbonek is not King Pelles, who leaves the hall first | in quiz 09 King Pelles is the maimed king |
| 12 | the Maimed King at Carbonek is healed with the blood of the spear | by the question, in Chretien's line of the story |

Passages that cannot be read for certain have no card: "none of the seven fellowships" (05), the man in black's words on
"the great bird" (07), the Abbot's "third fowl" (08), and "never but my servant sin ye received the homage" (04).
