# Quizzes in English on medieval Latin texts

Questions and answers, in English, on medieval Latin texts read in the original, one folder
per text, each built into an online Quiz sample: a workbook in `apps/quiz/samples/` with one
tab, and so one quiz, per book of the text.

| Folder | Text | Tabs | Cards |
|---|---|---|---|
| `anticlaudianus` | Alan of Lille (Alanus ab Insulis), *Anticlaudianus*, about 1182: Nature's making of the perfect man, in a prose prologue, a verse prologue and nine books of hexameters | 9: a book each, the prologues with Book 1 | 402 |

- **Source:** IntraText's edition of the Latin text (`LAT0842`), a page per section of the
  poem, each headed by its lines ("[1-17]"). The poem is in the public domain, so cards may
  quote a few Latin words where the question needs them. `medieval.py` fetches the pages
  once into `cache/` (git-ignored). IntraText's line ranges are taken as they stand, though
  a few are wrong (Book 3's "137-150" runs to line 224, and Book 1 and Book 4 each have a
  range that overlaps the one before); they are for finding a passage, not for citing.
  The text has misprints from its scanning ("Hie" for hic, "fl" for fi as in "flgura",
  "Intamia" for Infamia): cards never teach one, and the source is not changed.
- **`medieval.py`:** the commands of `tools/steiner/quiz.py` (`tabs`, `outline`, `read`,
  `check`, `review`, `build`) for the texts here; run it without arguments for what they
  do. Homebrew's Python 3.9 has no certificates for IntraText's https: run it with
  `/usr/bin/python3` the first time, when it fills the cache.
- **Sections:** a tab's "paragraphs" are IntraText's sections of its books, numbered through
  the tab from 1; `read` and `review` head each with its book and lines. Lines of verse are
  joined with " / ". The numbers are for checking only and stay out of the workbook.
- **`book.json`:** the workbook's name, `public`, `language` (`la`: `check` does not look for
  an English answer's words in the Latin), the source, and the tabs: a tab's name (its quiz's
  name in the app, at most 31 characters) and the `parts` of the poem it covers, as `read`
  names them ("Prose prologue", "Verse prologue", "Book 1").
- **`NN.tsv`:** a tab's cards, as in `tools/steiner`: question, answer, and the section(s) the
  answer comes from ("12" or "12, 14"). Lines starting with # are comments.
- **Names decide the group:** "Medieval 1182 Anticlaudianus.xlsx" puts its quizzes in the
  group Medieval, 1182 Anticlaudianus (`sampleGroup` in `shared/quiz`); the year it was
  written keeps the texts in their order.
- **Checked twice**, as in `tools/steiner`: every tab is read against the Latin by someone
  other than its writer, with `medieval.py review`.
  The first reading of the Anticlaudianus (2026-12) found some ten cards that misread
  the Latin (a direction, a number, whose hand or view it was) and a few whose answer another
  card's also fitted, and added some 65 cards on what the writers had left out.
- **After a change:** `medieval.py check <text>`, `medieval.py build`, then regenerate the
  catalog (the command is in `SampleCatalogTest`'s comment). A card whose question or
  answer changes starts again without its progress.

## Writing cards

The rules of `tools/steiner/README.md` (Pick, Match, one answer per question, answers not
overlapping in a tab, answers alike in form, in our own words), with these:

1. **Cover the text.** The Anticlaudianus is an allegory told in pictures and speeches: who
   speaks, acts, makes or gives what, and to whom; what is seen (dress, paintings, materials,
   colours, objects, places) and what each picture or figure stands for where the poem says
   so; the order of events; and the arguments of the speeches. About one card for every 90 to
   120 Latin words, at most about 55 in a tab.
2. **English, with the poem's own names.** The personifications go by their English names
   (Nature, Reason, Concord, Prudence, Faith, Nobility, Fortune, Discord, Avarice), except
   those the poem itself names in Greek or as persons: Phronesis (the poem's Fronesis, who is
   also Prudentia and Sophia), Noys, Allecto, Megaera. Name the liberal arts as such (Grammar,
   Logic, Rhetoric, Arithmetic, Music, Geometry, Astronomy) where the poem's description makes
   plain which art a maiden is; Theology is the poem's "queen of the pole" and Faith her
   sister. Ancient and biblical people in their usual English spelling (Judith for Ytis,
   Phinehas for Finees, Pyrois for Pyrous), with the poem's medieval spelling (u for v, e for
   ae) left out of answers.
3. **Ask what the text says**, not what commentators add: if the poem does not say the five
   horses are the five senses, a card says what it does say about each horse. Name whose view
   it is when it is not the narrator's ("In Nature's speech, ..."). The poem's theology,
   cosmology and its claims about women, Jews or pagans get cards like any other, in its terms.
4. **A question stands alone:** it names its people and, where it helps, its book ("In Book 4,
   ..."), not "she" or "this", and has one clear answer.
5. **Short answers:** a term, name or phrase, up to about 8 words, at most 90 characters;
   lower case unless a name, no full stop, no yes or no.
6. **Each answer once in a tab**, and none that is also right for another question of the
   tab. Phronesis, Nature and Reason are the answer to many questions: ask each of them at
   most once, and ask the other facts from the other side.
