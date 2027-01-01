# Quizzes on Bulwer-Lytton's *Zanoni*

Questions and answers on Edward Bulwer-Lytton's Rosicrucian novel of 1842: the immortals Zanoni and
Mejnour, the singer Viola Pisani and the painter Clarence Glyndon, in Naples and in the Paris of the
Terror. One quiz for a chapter or a few, built into one online Quiz sample.

| Folder | Text | Quizzes | Cards |
|---|---|---|---|
| `zanoni` | Edward Bulwer-Lytton, *Zanoni*, London 1842: seven Books in 81 chapters, and the author's prefaces and closing note | 39 | 1,622 |

By Book: I *The Musician* 193 cards, II *Art, Love, and Wonder* 193, III *Theurgia* 323, IV *The Dweller of the
Threshold* 272, V *The Effects of the Elixir* 114, VI *Superstition Deserting Faith* 82, VII *The Reign of
Terror* 385, the prefaces and the key 60. That is a card for some 95 words, closer than the usual one for 110 to 160:
the chapters of teaching (Zanoni on art, Mejnour's lessons, Zanoni's letters) are dense.

## The text and its rights

Project Gutenberg's ebook 2664, a proofread text. *Zanoni* came out in 1842 (Saunders and Otley,
London, three volumes); Bulwer-Lytton died in 1873, so the book is in the public domain everywhere.
The cards are in our own words all the same, and the workbook does not carry the text.

- **Read:** the author's Introduction (January 1842), the epistle to the sculptor John Gibson
  (May 1845), the preface of 1853, all chapters with their mottoes and footnotes, and the closing
  Note with "Zanoni Explained", the key by "one of our most eminent living writers" whom the text
  does not name.
- **Left out:** the first of the two introductions, signed "W.M." It is by the editor of the later
  edition Gutenberg copied (which one, its page does not say), not by Bulwer-Lytton, and it tells how
  the novel ends. The list of plates and Gutenberg's own pages are left out too.

## Files

- `zanoni.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its
  docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`.
- `zanoni/book.json` names the workbook, the source and the tabs: a tab's `parts` are its chapters
  (`3.IV` is Book III, chapter 4), a Book's own motto (`BOOK III`), or one of the pieces around the story.
- `zanoni/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the text, fetched once.
- A paragraph number counts the tab's paragraphs from 1. A chapter's mottoes are one paragraph, and
  a line of dialogue joins the paragraph before it (`SHORT` and `FULL` in `zanoni.py`). The numbers
  change if that does: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and, since it is a story:

- **The plot in the order it comes, and the teaching as much again:** the brotherhood, the elixir, the
  Dweller of the Threshold, Adon-Ai, the training of a neophyte, and what the novel says about art, faith,
  fear and death.
- **Nothing is given away early.** A quiz uses only what the novel has told by its last chapter, and calls a
  mysterious figure what the chapter calls it. So the prefaces and the Note come last: the key says
  what every character stands for, and what becomes of them.
- **Whose view it is.** The narrator, Zanoni, Mejnour, Glyndon and Nicot disagree; the question names
  the holder. Gossip is asked as gossip.
- **The characters' names** fit too many questions: each is an answer at most once a quiz.
- **History is the novel's.** Cazotte's prophecy, Robespierre's last days and the real people around him are
  asked as the novel tells them, with its dates and its spelling of names (see the last section).
- **A quiz's name** says what it is about without giving away the story or a card's answer.
- **Mottoes** get a card only where the author is worth knowing.
- **Read by others.** A second reader, who had not seen the writing, compared every card with its
  paragraphs, and found few wrong but added over 100; the cards that reader added, reworded or gave a new answer
  (217) went to a third, who mended 22 more. The cards of the last section's points went to a reader of
  their own.

Then `python3 -I tools/zanoni/zanoni.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).

## Where the book differs from the usual account

The cards ask these points as the novel, its notes or its characters give them, and carry no correction. The
usual account here is from general knowledge, not looked up.

| Quiz | In the novel | Usually |
|---|---|---|
| 01 | Politiano's *Orfeo* produced in 1475; Monteverde's performed in Venice in 1667 | about 1480; Monteverdi's in Mantua in 1607 |
| 01 | the Tyrolese violin maker Steiner | Jacob Stainer |
| 03 | the man who cried woe on Jerusalem's walls did so for seven days (Cazotte's story) | seven years, in Josephus |
| 04 | Rene Dumas is a native of Nancy | born in Jussey |
| 07 | the sentence on the luminous soul is in the second book of Marcus Aurelius | in the eleventh |
| 08 | a work of John Bringeret, printed in 1615, on the Rosicrucians | Johann Bringer printed an edition of the *Fama* that year |
| 19 | the Arabians of Damus taught a wandering German in 1378 (Mejnour's account) | the *Fama* has Damcar, and 1378 is the year Rosenkreutz was born |
| 23 | the Athenian dedicated the temple above the sea to wisdom | Poseidon's, if it is the one at Sunium |
| 29 | Robespierre lives in the house of Citizen Dupleix | Maurice Duplay |
| 37 | Andre Chenier is beheaded on the 8th of Thermidor | on the 7th |

Names stand as the novel spells them: Jacopi Peri (Jacopo), Champfort (Chamfort), Coreggio (Correggio),
Sandivogius (Sendivogius), Von Helmont (Van Helmont), Tritemius (Trithemius), Tanuccini (Tanucci), Thorwaldsen
(Thorvaldsen). Only what looks like a misprint is passed over, such as "Collet" once for Collot d'Herbois.

Where the novel itself has two accounts, both are asked: in quiz 22 Viola wakes and finds Zanoni gone from her
side, and the inquiry finds that he had not stirred from his study.
