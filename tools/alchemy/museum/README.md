# Quizzes on *The Hermetic Museum*

Questions and answers on *The Hermetic Museum, Restored and Enlarged*, Arthur Edward Waite's edition in
English (two volumes, London: James Elliott and Co., 1893) of the *Musaeum Hermeticum* printed in Latin at
Frankfurt in 1678: twenty-two alchemical tracts by many hands. Built into the online Quiz sample
`Alchemy 1678 Hermetic Museum.xlsx` with `tools/steiner/quiz.py`.

| Tract | Tabs | Cards |
|---|---|---|
| Waite's preface, the preface of 1678, *The Golden Tract concerning the Stone of the Philosophers*, by an anonymous German adept | 01 to 04 | 182 |
| *The Golden Age Restored*, by Henry Madathanas | 05 | 51 |
| *The Sophic Hydrolith, or Water Stone of the Wise* | 06 to 09 | 191 |
| *A Demonstration of Nature*, given to John A. Mehung (Jean de Meung) | 10 to 11 | 73 |
| *A Short Tract, or Philosophical Summary*, by Nicolas Flamel | 12 | 27 |
| *The Only True Way* | 13 | 46 |
| *The Glory of the World, or Table of Paradise* | 14 to 20 | 291 |
| *A Tract of Great Price*, published by a German sage in 1423 | 21 | 38 |
| *The Book of Alze* | 22 | 35 |
| *The Book of Lambspring* | 23 | 30 |
| *The Golden Tripod*: Michael Maier's dedication, the *Practica* and Twelve Keys of Basil Valentine | 24 to 27 | 143 |
| *The Chemical Treatise called Believe-Me, or The Ordinal of Alchemy*, by Thomas Norton | 28 to 33 | 252 |
| *The Testament of Cremer* | 34 | 30 |
| *The New Chemical Light*, published by Michael Sendivogius | 35 to 38 | 175 |
| *The New Chemical Light*, second part: *Concerning Sulphur* | 39 to 41 | 109 |
| *An Open Entrance to the Closed Palace of the King*, by Eirenaeus Philalethes | 42 to 44 | 123 |
| *A Subtle Allegory concerning the Secrets of Alchemy*, by Michael Maier | 45 to 46 | 97 |
| *The Metamorphosis of Metals*, by Philalethes | 47 to 48 | 72 |
| *A Brief Guide to the Celestial Ruby*, or *Short Vade Mecum*, by Philalethes | 49 | 56 |
| *The Fount of Chemical Truth*, by Philalethes | 50 | 35 |
| *The Golden Calf*, by John Frederick Helvetius | 51 to 52 | 93 |
| *The All-Wise Doorkeeper* | 53 | 31 |
| | **53** | **2,180** |

The edition was printed in 1893 and is in the public domain in the United States, Waite's own preface with
it. Waite died in 1942. The cards are in our own words, and the workbook does not carry the text to read.

The year in the file's name is the Latin collection's: the title page of the second volume calls the book
"now first done into English from the Latin original published at Frankfort in the year 1678". Waite's
preface adds that the collection of 1678 enlarged a smaller one of 1625.

The titles and names are those of the book's own contents pages.

## Files

- `../museum.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its docstring):
  `tabs`, `outline`, `read`, `check`, `review`, `build`, and `texts` and `whole` for the tracts.
- `book.json` names the workbook, the sources, the tracts (`texts`) and the tabs. A tract is one or more
  stretches of a source, each given by the line it starts after and the line it stops before; `mend` holds
  passages the scan garbles, with what they should read; `short` is the number of words under which a
  paragraph goes with the next one; `split` cuts the Sages' sayings of *The Glory of the World* apart. A tab
  names its tract (the first tab three texts, numbered through) and a part of it with `from` and `to`.
- `misread.json` lists single words the scan misreads.
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the texts, fetched once from archive.org. Only `build` works
  without them.

Paragraph numbers change if `museum.py`, `mend`, `short`, `split` or the stretches change how the text is
divided: check every card then.

## The text

- **Sources.** Archive.org's machine readings of a scan of both volumes (`india.history.resource.84871` and
  `india.history.resource.84873`), and a copy of the text from an older website
  (`TheHermeticMuseum`), used where the scan has a gap: *An Open Entrance*, the end of chapter XIII to
  chapter XVII (pages 179 to 182 of volume 2), and the whole *Book of Lambspring*, whose title, preface and
  mottoes the scan did not read.
- **Checked** against that web copy word by word: 95 to 99.7 percent the same, tract by tract, the rest being
  misread words and opening lines out of place, now mended where they were found. No other passage is missing.
  The web copy lacks *The Golden Age Restored*, *Flamel's Summary*, *Norton's Ordinal*, *The New Chemical
  Light*, *Concerning Sulphur*, *Helvetius' Golden Calf* and *The All-Wise Doorkeeper*: these rest on the scan
  alone.
- **Still garbled** in places, above all in *Norton's Ordinal* (chapters III to V), a few phrases of
  *Concerning Sulphur*, the signs and inscriptions of the *Golden Calf*, and the Hebrew, Latin and symbols of
  the *Doorkeeper*. A word, name or number that cannot be read for certain has no card.

## The cards

- The tracts have many authors, about half of them unnamed, and they quote and contradict each other. A question
  names its tract, author, speaker or the sage quoted, unless the tab's name makes clear whose claim it is.
- Alchemy, medicine, astrology and the tales of adepts are asked as the author's, never as chemistry or
  medicine that works. Many recipes use poisons: they are asked for what the author claims and means, and no
  card is a list of steps or a dose.
- *The New Chemical Light* and *Concerning Sulphur* were published by Michael Sendivogius, and Waite's preface
  gives the former to Alexander Seton. The cards name the tract or "its author". Waite also reports the
  doubts about "John Cremer, Abbot of Westminster": the abbey knows no abbot of that name.
- Lambspring's cards name the figure and ask what the verses say. The engravings are not in the quizzes.
- What a tract says is asked as its own account, also where it differs from the usual one, or from another
  tract or chapter (below). No card carries a correction.

## Where the book differs from the usual account

The usual account here is general knowledge, not looked up. The cards ask what the tract says and name it.

- **The Bible and the sages.** *The Golden Age Restored* gives Solomon eight hundred concubines. *The Sophic
  Hydrolith* has a verse on tin and copper from "Ecclesiast. XI", lets Solomon speak in the Book of Wisdom,
  has "knowledge" in Proverbs 22, gives words of Sirach to Ecclesiastes and cites 1 John 2 for a verse of
  chapter 4; *A Demonstration of Nature* gives Solomon a verse of Sirach. *The Glory of the World* quotes a
  verse from David's psalms that the usual Psalms do not have in these words, has Adam created on March 15 and
  lets him live five hundred years, and in a later part nine hundred. Norton gives Miriam the saying that life is short.
- **Myth and history.** In *An Open Entrance* the serpent swallows Cadmus himself before his companions, and the
  brazen serpent is ground to powder. Maier has Cicero translate the Sibyl, makes Heliopolis another name of
  Thebes and lets Avicenna live in Spain. Norton names Chaucer's "Canon's Tale". Helvetius puts
  Alexander the Scot in 1660. In the *Doorkeeper*, Aquarius rules the thighs, as Sagittarius does (its Latin has
  *tibias* and *coxas*).
- **Two accounts in the book itself**, both asked: the Soul is fire and the Spirit the Moon (Isindrus), or oil and
  water (Anaxagoras); Basil Valentine's sulphur is dyed with its own color and gives up its original one; Norton
  counts three silver women and four golden men in Catalonia, and his inscriptions make the second woman gold; the
  life of all things is fire or heat (*New Chemical Light*, Eleventh Treatise) or air (Twelfth); the doves are
  Diana's (*An Open Entrance*, chapter II) or Venus's (XI); its gold is not meant metaphorically (XIV), and the
  chapters are (XVIII); Maier's Phoenix is purple (the Sibyl) or red (the epigram); the colors of the *Celestial
  Ruby* are white, black, white and red, or black, white and red.
- **Left out** as a probable misprint of the edition: in *Concerning Sulphur* "fire and air" strive "through the
  mediation of air" (tab 40, paragraph 20), where the sentences around it speak of fire and water.

## Checking

Each tab was written by one agent (1,901 cards) and read card by card against the text by a second, fresh one.
These readers found eight cards wrong, mended the ambiguous ones, dropped nine and added about 260. A third
agent read the 333 cards that had been added or reworded and found none wrong. The rest have been read twice, by
their writer and one reader.

On 2026-12-31, 28 cards were added and one was changed for the points of the section above that had been left out or
worded around. A fresh reader compared these with the text and found none wrong.
