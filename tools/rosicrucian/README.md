# Quizzes on the three Rosicrucian texts

Questions and answers, in English, on the three texts that started the Rosicrucian
movement, one folder per text, each built into an online Quiz sample: a workbook in
`apps/quiz/samples/` with one tab, and so one quiz, per part of the text.

| Folder | Text | Tabs | Cards |
|---|---|---|---|
| `fama` | *Fama Fraternitatis*, or a Discovery of the Fraternity of the Rosy Cross (1614) | 2: Brother C.R.'s life and the first brothers; the vault and what the brothers declare | 87 |
| `confessio` | *Confessio Fraternitatis*, the Confession of the Fraternity, written to the learned of Europe (1615), with its preface | 1 | 47 |
| `wedding` | *The Chymical Wedding of Christian Rosenkreutz*, anno 1459 (1616), seven days | 8: a day each, the long third day in two | 369 |

- **Sources**, both in the public domain, so cards may quote them:
  - the Fama and the Confessio in Thomas Vaughan's translation (as Eugenius Philalethes,
    1652), Wikisource's transcription *The Fame and Confession of the Fraternity of R. C.*,
    read through Wikisource's API. Its spelling is of 1652 (shal, finde, Physick); the
    cards are in today's spelling.
  - the Chymical Wedding in Ezechiel Foxcroft's translation (1690), in Benjamin Rowe's
    edition of 2000 in today's spelling ("No part of this document is copyrighted or
    copyrightable"), as archive.org's text of it (item `ChymicalWeddingOfChristianRosenkreutz`).
    The 1690 print itself has only an unreadable text on archive.org, and A. E. Waite's
    reprint (*The Real History of the Rosicrucians*, 1887) shortens it.

  `rosicrucian.py` fetches each source once into `cache/` (git-ignored). Sacred-texts.com,
  which has all three, refuses automated readers.
- **`rosicrucian.py`:** the commands of `tools/steiner/quiz.py` (`tabs`, `outline`, `read`,
  `check`, `review`, `build`) for the texts here; run it without arguments for what they do.
- **Paragraphs:** the source's paragraphs, numbered from 1 for each source page: the Fama,
  the Confessio (after the three paragraphs of its preface, which Vaughan prints at the end
  of the Fama), a day of the Chymical Wedding. Short lines (titles, lines of verse) join the
  paragraph before them with " / ". In the Chymical Wedding, "Page N" lines are dropped, a
  paragraph cut by a page break is joined again, and words broken at a line's end are mended.
  The numbers are for checking only and stay out of the workbook.
- **`book.json`:** the workbook's name, `public` (cards may quote the text, so `check` does
  not point it out), `source` (a Wikisource page, or an archive.org text with the lines it
  runs from (`start`) and up to (`until`), or `parts`, several of these numbered through) and
  the tabs: a tab's name (its quiz's name in the app, at most 31 characters), its own
  `source` if it has one, and `from` and `to` when it covers only some paragraphs.
- **`NN.tsv`:** a tab's cards, as in `tools/steiner`: question, answer, and the paragraph(s)
  the answer comes from ("12" or "12, 14"). Lines starting with # are comments.
- **Names decide the group:** "Rosicrucian 1614 Fama Fraternitatis.xlsx" puts its quizzes in
  the group Rosicrucian, 1614 Fama Fraternitatis (`sampleGroup` in `shared/quiz`); the year
  of the first print keeps the texts in their order.
- **Checked twice**, as in `tools/steiner`: every text is read against the source by someone
  other than its writer, with `rosicrucian.py review`.
- **After a change:** `rosicrucian.py check <text>`, `rosicrucian.py build`, then regenerate
  the catalog (the command is in `SampleCatalogTest`'s comment). A card whose question or
  answer changes starts again without its progress.

## Writing cards

The rules of `tools/steiner/README.md` (Pick, Match, one answer per question, answers not
overlapping in a tab, answers alike in form, in our own words where we can), with these:

1. **Cover the text.** The Fama and the Confessio are dense: every claim, person, place,
   rule, object, inscription and number they rest on, about one card for every 90 to 130
   words. The Chymical Wedding is a story told in images: who does what, where and to whom;
   what is seen (colours, clothes, objects, inscriptions, verses, numbers); the trials and
   who passes them; the order of events; and what the text itself says things mean. About
   one card for every 100 to 130 words, at most about 55 in a tab.
2. **Today's spelling** for the 1652 Fama and Confessio (Cyprus, physic, shall), but the
   texts' own names and terms: Brother C.R., Fez, the book M, Theophrastus, Minutum
   Mundum, the brothers by their initials (I.O., P.D.); the Chymical Wedding's Virgin,
   the Lord of the Tower, Atlas, Sponsus and Sponsa. Vaughan's Fama calls the Arabian
   city of the wise men Damasco, as it calls Damascus, where the German has Damcar
   (and Waite's reprint puts Damcar back): the Fama's cards say Damasco, the
   Confessio's Damcar, as each text does (its "Damear" is a misprint). Latin inscriptions and mottoes
   may be answers as they stand ("Post CXX annos patebo"); a card on one may also ask what
   it means where the text says so.
3. **Ask what the text says**, not what later Rosicrucians, Andreae's biographers or
   alchemical readings add; the narrator of the Chymical Wedding is "Christian
   Rosenkreutz" or "the narrator", as the question needs. Name whose view it is when it is
   not the fraternity's or the narrator's. Nothing is left out for being harsh or dated
   (the Pope as Antichrist, Mahomet): such claims get cards like any other, in the text's
   terms.
4. **A question stands alone:** it names its people, places and day ("On the third day,
   ...", "In the Fama, ..."), not "he" or "this", and has one clear answer.
5. **Short answers:** a term, name or phrase, up to about 8 words, at most 90 characters;
   lower case unless a name, no full stop, no yes or no.
6. **Each answer once in a tab**, and none that is also right for another question of the
   tab. In the Chymical Wedding the Virgin, the narrator and "the King" are the answer to
   many questions: ask each of them once, and ask the other facts from the other side.
