# Quizzes on Wolfram von Eschenbach's *Parzival*

Questions and answers on the whole of *Parzival* in Jessie L. Weston's English verse: Gamuret in the East, the boy brought up in
the forest, the Grail castle and the question not asked, Gawain's adventures, Trevrezent's teaching, the brother from the East, the
healing of Anfortas, and Lohengrin. Most Books have two quizzes, the shorter Books VIII and XI one, and Book IX, with Trevrezent's
teaching on the Grail, three; three more ask about Weston's own introduction, essays and notes. They are built into one online Quiz
sample, `Grail 1210 Parzival.xlsx`.

| Quizzes | Text | Cards |
|---|---|---|
| 01, 02 | Book I: Gamuret sets out, Patelamunt set free | 115 |
| 03, 04 | Book II: Kanvoleis tournament, Herzeleide's sorrow | 107 |
| 05, 06 | Book III: The fool in the forest, Nantes and Gurnemanz | 120 |
| 07, 08 | Book IV: The queen of Pelrapär, Klamide's challenge | 102 |
| 09, 10 | Book V: The Grail castle, Sigune and Jeschute | 120 |
| 11, 12 | Book VI: Blood on the snow, Kondrie's curse | 120 |
| 13, 14 | Book VII: Gawain at Beaurosch, The battle at Beaurosch | 115 |
| 15 | Book VIII: Gawain and Antikonie | 60 |
| 16 to 18 | Book IX: Good Friday, Trevrezent on the Grail, Trevrezent's counsel | 175 |
| 19, 20 | Book X: Gawain and Orgeluse, Lischois and the ferryman | 103 |
| 21 | Book XI: The Castle of Wonders | 59 |
| 22, 23 | Book XII: Gramoflanz's garland, Orgeluse's story | 106 |
| 24, 25 | Book XIII: Feast and messengers, Klingsor and Arthur | 109 |
| 26, 27 | Book XIV: Friend against friend, Itonje and Gramoflanz | 113 |
| 28, 29 | Book XV: The heathen stranger, News at the Round Table | 113 |
| 30, 31 | Book XVI: The healing question, The font and the swan | 118 |
| 32 | Weston's introduction, with her appendices on the Angevin allusions and the names | 60 |
| 33 | Her four excursuses | 60 |
| 34 | Her notes to the sixteen Books | 60 |
| **34** | | **1,935** |

## The text and its rights

Wolfram von Eschenbach, *Parzival: A Knightly Epic*, translated by Jessie L. Weston, two volumes, London 1894: the first English
translation, as her introduction says. The text is Project Gutenberg's ebooks
[47297](https://www.gutenberg.org/ebooks/47297) and [47298](https://www.gutenberg.org/ebooks/47298), made from the anastatic reprint of
that edition (New York, G. E. Stechert & Co., 1912, as its title page says). Printed before 1931, it is in the public domain in the
United States. The cards are in our own words all the same, and the workbook does not carry the text.

- **Read:** all sixteen Books of the poem; Weston's introduction, her appendices on the Angevin allusions and the proper names, her
  four excursuses, and her notes, a few of them by Alfred Nutt (signed A. N. in the book).
- **Left out:** her prose "argument" before each Book, which only sums up the verse (`outline` and `read` show it as a help; one card, in
  01, asks where it differs); the
  publisher's list at the end of volume 1; Project Gutenberg's own pages and its transcriber's notes.
- **The year in the workbook's name** is rough. Weston puts the poem "within the first fifteen years of the thirteenth century".

## Files

- `../parzival.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its docstring): `tabs`, `outline`, `read`,
  `check`, `review`, `build`.
- `book.json` names the workbook, the two volumes and the tabs: `5:1-396` is lines 1 to 396 of Book V, `Excursus C` or `Notes 9` a part of
  Weston's own pages.
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the two volumes, fetched once.
- **Paragraphs** are numbered from 1 in each tab. In the poem they are stanzas: a short one joins the one before it, and a long one is
  cut after a line that ends a sentence, so that each has about 100 words (`SHORT`, `FULL`, `LONG` and `PIECE` in `parzival.py`). Each
  begins with the numbers of its lines in the Book, by which Weston's notes cite them. The numbers change if those settings do: check
  every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and, for this poem:

- **The story in the order it comes**, with every adventure, castle and lady named in the question, since a question is also met outside its quiz.
- **The Grail as closely as the text allows:** Books V, IX, XV and XVI have a card for some 110 words or fewer, the others for about 130.
- **It is Wolfram's version.** The Grail is a stone here; other tellings differ. Questions that could be taken for the legend at large say "in
  Wolfram", and a claim is its speaker's: Trevrezent's, Kondrie's, Sigune's, or the poet's own.
- **Nothing is given away early:** a quiz uses only what the poem has told by then, and calls a figure what the lines call them.
- **Names** as Weston spells them, without her accents (Sigune, Orgeluse, Arnive, Repanse de Schoie); umlauts stay (Monsalväsch, Pelrapär,
  Plimizöl). She calls the hermit Trevrezent, the Grail's messenger Kondrie, and Parzival's half-brother Feirefis.
- **Weston's pages are of 1894:** her views and those of the scholars she cites are asked as theirs.
- **Read by others.** A second reader, who had not seen the writing, compared every card with its paragraphs. Most quizzes (01 to 06, 09, 13,
  14, 16 to 18, 21, 23, 24, 27 to 33) were read a third time for exactness alone: what was left were mostly cards that claimed a little
  more than the verse.

## Where the book has two accounts

Nothing is corrected; where the poem, or Weston beside it, tells a matter in two ways, both are asked, each named as its teller's:

| Quizzes | One account | Another |
|---|---|---|
| 01 | the king of Scotland is Eisenhart's uncle (Weston's prose argument to Book I) | his cousin (her verse) |
| 03, 04 | Galoes's queen died of grief for him (the poet) | his death has grieved her little (Kailet) |
| 05 | Schionatulander was slain guarding Parzival's kingdom (Sigune) | a hound's leash brought about his death (Sigune) |
| 07, 08 | Klamide killed Schenteflur with his own hand (the queen of Pelrapär) | Kingron killed him (Kingron, and Klamide himself) |
| 17, 30 | whether God forgave the spirits who took no side is not known (Trevrezent in Book IX) | they are lost forever (Trevrezent in Book XVI) |
| 22 | Klingsor brought the magic pillar from Feirefis's lands (the poet) | it was stolen from Queen Sekundille (Arnive) |
| 29, 32 | the Arabic names of the seven planets are in Book IV (Weston's Appendix B) | Kondrie tells them in Book XV (the verse) |

Then `python3 -I tools/grail/parzival.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
