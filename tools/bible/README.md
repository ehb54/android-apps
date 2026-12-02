# Quizzes on books of the Bible

Questions and answers on books of the King James Version, one folder per book, each
built into an online Quiz sample: a workbook in `apps/quiz/samples/` with one tab, and
so one quiz, per chapter.

| Folder | Book |
|---|---|
| `matthew` | The Gospel according to St. Matthew |
| `mark` | The Gospel according to St. Mark |
| `luke` | The Gospel according to St. Luke |
| `john` | The Gospel according to St. John |
| `revelation` | The Revelation of St. John the Divine |

- **Source:** the King James Version (1769 text) on eBible.org, one page per chapter,
  which is in the public domain ("You may copy the King James Version of the Holy Bible
  freely"). Cards may use its words.
- **`bible.py`:** the commands of `tools/steiner/quiz.py` (`tabs`, `outline`, `read`,
  `check`, `review`, `build`) for the books here; a card's "paragraphs" are its verses.
  Run it without arguments for what they do.
- **`book.json`:** as in `tools/steiner`, plus `verses` (the pages are eBible.org
  chapters) and `public` (cards may quote the text, so `check` does not point it out).
  A tab's name is the book, the chapter and a short title of ours, at most 31
  characters: "Matthew 05 Sermon on the Mount".
- **Names decide the group:** a workbook is called "Bible 40 Matthew.xlsx", the number
  being the book's place among the 66 books of the Bible (Matthew 40, Mark 41, Luke 42,
  John 43, Revelation 66), so its quizzes are in the group Bible, 40 Matthew, and the
  books keep the Bible's order there; another book joins in its place (Genesis 01).
- **Checked twice**, as in `tools/steiner`: every book is read against the text by
  someone other than its writer, with `bible.py review`.
- **After a change:** `bible.py check`, `bible.py build`, then regenerate the catalog
  (the command is in `SampleCatalogTest`'s comment).

## Writing cards

The rules of `tools/steiner/README.md` (Pick, Match, one answer per question, answers
not overlapping in a tab, answers alike in form), with these for the Bible:

1. **Cover the chapter.** Who does what, where and to whom; who says what to whom; the
   parables, miracles and signs, and what the text itself says they mean; names,
   places, numbers, times, images; the order of events. About one card for every one
   and a half to two verses (the Gospels came to 1.5 to 1.7): more where nearly every
   verse brings a name, number or image (Revelation, about one a verse), fewer where a
   speech repeats itself; at most about 50 for any chapter. A long list of names (a
   genealogy) gets cards only for its notable names and numbers.
2. **The King James words.** Use its names and spellings (Esaias, Elias, Jonas,
   Gadarenes, publicans, the Comforter) and its terms, but spell its æ as ae (Caesar,
   Galilaeans), which can be typed. A well-known saying may be asked in its own words,
   leaving out the part that is the answer.
3. **Ask what the text says**, not what tradition, harmonies of the Gospels or later
   teaching add: the wise men of Matthew 2 are neither counted nor named, and a card on
   Luke does not borrow from Matthew. Say who holds a view when it is not the narrator's
   ("What do the Pharisees say ...?"). Nothing is left out for being hard or offensive.
4. **A question stands alone**: it names the book's people and places as the chapter
   does, not "he" or "this", and has one clear answer.
5. **Short answers**, lower case unless a name, no full stop, no yes or no.
6. **Each answer once in a tab**, and none that is also right for another question of
   the tab. In a Gospel chapter Jesus, Peter and "the disciples" are the answer to many
   questions: ask each of them once, and ask the other facts from the other side.
