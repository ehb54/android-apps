# Quizzes on P. D. Ouspensky's *Tertium Organum*

Questions and answers on Ouspensky's book of higher space, time and consciousness, one quiz per
chapter, built into an online Quiz sample in the group Ouspensky.

| Folder | Text |
|---|---|
| `tertium` | P. D. Ouspensky, *Tertium Organum (The Third Organ of Thought): A Key to the Enigmas of the World*, translated from the Russian by Nicholas Bessaraboff and Claude Bragdon, Rochester, N.Y., Manas Press, 1920: 23 chapters, the conclusion and the table of the four forms of consciousness |

The title page and the copyright notice say 1920: it is the first English edition, printed in the
United States, and in the public domain there. Most other countries count from the death of the author and
the translators (Ouspensky died in 1947, Bragdon in 1946), so the cards are in our own words and the
workbook does not carry the text to read. Bragdon's introduction is not Ouspensky's and is left out; so are
the translators' footnotes.

## Files

- `ouspensky.py` reads the book; its commands are those of `tools/steiner/quiz.py` (see its docstring):
  `tabs`, `outline`, `read`, `check`, `review`, `build`, and two of its own, `mended` and `second` (below).
- `tertium/book.json` names the workbook, the sources, the chapters (each one's first line, the next
  one's, and how it opens, since a chapter's first letter is a picture), the tabs, and misreadings mended by hand.
- `tertium/table.json` puts the closing table together: the scan reads it straight across its ten columns,
  so the file lists, for each cell, the pieces that belong to it, and in brackets the few words the scan lost.
- `tertium/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored) keeps the two texts from archive.org, fetched once.

## The text

- **Two editions, one taught.** The cards teach the 1920 text (`tertiumorganumth00uspe`). Knopf's revised edition of
  1922 (`tertiumorganumth0000pdou_o0p8`, the printing of April 1928) is only used to read what the first
  edition's scan spoiled: where a word there has signs among its letters or is met nowhere, and the second edition
  has a known word much like it at the same place, that word is taken. `mended` lists every such word and
  those left as they were; `second` shows a paragraph beside the 1922 wording.
- **They differ.** The second edition revises wording and thought, the closing table above all: for 1920 man of the
  third form lives in "conscious automatism", for 1922 in unconscious automatism, conscious automatism being
  the fourth form's. The cards follow 1920, and the one on this point names that edition.
- **The numbers of paragraphs** count from 1 in each tab's chapters, footnotes among them (`[Note: ...]`).
  They change if the reader changes how it divides the text: check every card then.
- `^` stands for a power: ∞^∞ is infinity raised to infinity.

## Tabs

A quiz per chapter; chapter III is short and shares one with II, the long XVI, XXII and XXIII are split, the end of
XXIII has the conclusion with it, and the closing table is a quiz of its own. So a tab's number is not the
chapter's. In all, 1,257 cards:

| Quiz | Chapter | Cards |
|---|---|---:|
| TO 01 The known and the unknown | I | 42 |
| TO 02 Kant, Hinton, space sense | II, III | 51 |
| TO 03 Time as fourth dimension | IV | 49 |
| TO 04 The temporal body | V | 24 |
| TO 05 The line and the plane | VI | 50 |
| TO 06 Mathematics of dimensions | VII | 24 |
| TO 07 Human and animal mind | VIII | 56 |
| TO 08 How animals see the world | IX | 48 |
| TO 09 Time understood as space | X | 40 |
| TO 10 Science and relativity | XI | 47 |
| TO 11 Orders of phenomena | XII | 25 |
| TO 12 The hidden side of life | XIII | 51 |
| TO 13 The voices of stones | XIV | 35 |
| TO 14 Love and death | XV | 60 |
| TO 15 Man-in-himself | XVI, ¶1-44 | 32 |
| TO 16 Spirit or matter | XVI, from ¶45 | 51 |
| TO 17 The living universe | XVII | 58 |
| TO 18 Emotion and morals | XVIII | 60 |
| TO 19 The I and the Not-I | XIX | 49 |
| TO 20 The sense of infinity | XX | 34 |
| TO 21 Logic of the infinite | XXI | 52 |
| TO 22 Vedanta, marks of mystics | XXII, ¶1-67 | 39 |
| TO 23 Mystics of West and East | XXII, ¶68-151 | 56 |
| TO 24 Sufis, ether and nature | XXII, from ¶152 | 50 |
| TO 25 Bucke, cosmic mind | XXIII, ¶1-78 | 58 |
| TO 26 Two races and superman | XXIII, Conclusion, from ¶79 | 58 |
| TO 27 Forms of consciousness | the closing table | 58 |

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Whose claim it is.** Ouspensky often states a view in order to reject it (the positivist's, the
  materialist's, the dualist's), and quotes others for pages: Kant, Hinton, Mach, Oumoff, Van Manen, Carpenter,
  Nietzsche, James, Max Müller, Plotinus, Boehme, Lao-Tzu, Mabel Collins, Bucke and more. A question says whose
  view it asks for where that is not plain.
- **What he claims is asked as his.** That time is the fourth dimension of space, that an animal lives in two
  dimensions, that every infinity is equal to every other: the quiz asks what the book says, and does not
  settle it.
- **Nothing is left out** for being sensitive, dated or offensive (sex and asceticism, two species of men, ether and
  nitrous oxide): it gets cards in the book's terms, named as the book's.
- **"Time", "motion", "consciousness"** would answer half the questions one could ask of this book: each is
  an answer once in a tab at most, and the rest are worded more closely.
- **Names** have one spelling throughout: Dostoyevsky, Lobachevsky, Minkowski, Rozanov, Lutoslawski, Boehme, Müller;
  "Oumoff" and "Zendavesta" stay as the book prints them.

Every card was then read against its text by a second reader who had not written it, and the cards that the second
readers added or reworded by a third. After a change:
`python3 -I tools/ouspensky/ouspensky.py check tertium` and `build`, then regenerate the catalog
(`apps/quiz/DESIGN.md`).

## Where the book differs from the usual account

The cards ask what the book says, or the one it quotes, and say whose account it is; none carries a correction. What
follows is from general knowledge, not looked up:

- Lorentz's deductions are dated 1909 (XI); his papers on them are usually dated 1895 to 1904.
- Directions at 30 degrees instead of 90 would give nine dimensions (II).
- The "Letters to Flaccus" are quoted as Plotinus's (XIX); they are usually held to be R. A. Vaughan's composition
  (*Hours with the Mystics*). In them Plotinus has known the union three times, in Porphyry's *Life* four.
- Krishna's description of Mahadeva is credited to the Bhagavad Gita (XVII), whose vision is of Krishna himself.
- Rama's animal is a buffalo (XXII), which is usually Yama's.
- Bucke's millions of years to acquire cosmic consciousness (XXIII) stand in Ouspensky's shortened quotation of him.

Not asked, because the words cannot be read for certain in the scan: some lines of Lao-Tzu and Chuang-Tzu (XXII), the end
of one paragraph of XXI, and a few words of the closing table (`[...]`).
