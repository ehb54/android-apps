# Quizzes on The Works of Geber

Questions and answers on the alchemical works that go under the name of Geber, in the English of Richard
Russell, "a Lover of Chymistry" (London, 1678): one workbook, `Alchemy 1678 Works of Geber.xlsx`, built into
the online Quiz samples.

| Tabs | Work | Quizzes | Cards |
|---|---|---|---|
| 01 | *Of the Investigation or Search of Perfection*, after Russell's own preface | 1 | 39 |
| 02 to 09 | *Of the Sum of Perfection*, first book: what hinders the artist, the Art denied and defended, natural principles, the operations | 8 | 255 |
| 10 to 15 | *Of the Sum of Perfection*, second book: the nature of spirits and metals, medicines, the proofs of perfection | 6 | 208 |
| 16, 17 | *Of the Invention of Verity* | 2 | 51 |
| 18, 19 | *Of Furnaces*, with a recapitulation of the author's experiments | 2 | 49 |

## The text and the rights

- **Edition.** The reprint of 1928, "The Works of Geber, Englished by Richard Russell, 1678. A new edition with
  introduction by E. J. Holmyard" (J. M. Dent, London and Toronto; E. P. Dutton, New York; MCMXXVIII on the title
  page, the editor's preface dated 1928): archive.org's reading of a scan, `worksofgeberengl0000gebe`. Russell signs his
  preface May 3, 1678. The translation is in the public domain, and the reprint was published before 1931.
- **Left out:** Holmyard's preface, introduction, bibliography and glossary (1928), used only to understand
  the text; the pictures, which come from the Latin edition of Berne, 1545; and two short footnotes on words.
- **Compared** with archive.org's reading of a copy printed in 1686
  (`the-works-of-geber-the-most-famous-arabian-prince-and-philosopher`): it is the same text, and no stretch longer
  than 14 words of the reprint is missing there. A second item, `WorksOfGeber`, is that printing too, badly read.
- **Whose works.** Holmyard leaves open whether they are Jabir ibn Hayyan's, translated from Arabic originals nobody
  has found, or a European's of the Middle Ages. The cards say "Geber" for whoever wrote them; one asks what the
  headings of 1678 call him, an Arabian prince and philosopher.

## Where the book differs from the usual account

Nothing is left out or put right because it differs from history or science: the cards ask it as Geber's, or as the
1678 book's. The usual account is from general knowledge here, not looked up, but for the first point (Holmyard).

- The headings make the author an Arabian prince (tab 01).
- Copper scales washed out of a mine are digested by the sun into gold in three years (tab 05). Those who deny the
  Art say Nature takes a thousand years over metals (tab 03); Geber leaves the time open.
- Mercury in its own nature is heavier than gold (tab 10); gold alone sinks in it (tab 05).
- The imperfect metals have two orders in one paragraph, both asked (tab 11): by nearness to the perfect metals tin,
  lead, copper, iron; "as to medicine" copper, iron, tin, lead.
- The medicine goes from a hundredfold its weight to infinity, and makes gold and silver of mercury without end
  (tabs 14, 15).

## Files

- `../geber.py` reads the text and has the commands of `tools/steiner/quiz.py` (see its docstring): `tabs`, `outline`,
  `read`, `check`, `review`, `build`, and `odd`, which lists the words no word list has.
- `book.json` names the workbook and the source, each chapter (its key, its title, how its first line reads in the
  scan, and the line its heading begins with where that is not "CHAP."), and the tabs, each a list of chapters.
  `repairs` cuts out what the scan made of the pictures and mends the page where a picture stands in the text
  (one in *Coagulation*, after the printing of 1686); `misread` is what the scan misreads.
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer, numbered from 1 in each
  tab. The numbers change if the reader divides the text otherwise: check every card then.
- `cache/` (git-ignored) keeps the text, fetched once.

The scan reads the reprint's italic letters badly (`4rt`, `Su/phur`, `AZatter`); the reader mends what comes again
and again, and a few slips are left. The weights in the recipes cannot be read for certain, and no card has one.

## Writing and checking the cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Whose claim it is.** What metals are made of, what ails them and how they are perfected is asked as Geber's,
  never as chemistry that works. The Ancients, the modern philosophers, those who deny the Art and those who
  seek it in the wrong things are named where he reports them.
- **No card is a recipe to follow:** none asks for weights or for steps in order. The *Invention of Verity* and
  *Of Furnaces* are mostly recipes, so they have fewer cards, on what a thing is for, what he thinks of it and what
  sign shows success.
- **Words.** Gold, silver, copper, iron, tin, lead and mercury, not Sol, Luna, Venus, Mars, Jupiter, Saturn and
  argentvive; tab 05 has a few cards that teach the old names. His own word stands where it is what is taught
  (aludel, cineritium).
- **Three pairs of eyes.** A second reader, who had not seen the writing, compared every card with its paragraphs
  and every question with all the answers of its quiz; a third read the cards the second had added or given
  a new answer.

Then `python3 -I tools/alchemy/geber.py check` and `build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
