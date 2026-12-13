# Quizzes on H. P. Blavatsky's works

Questions and answers, in English, on the editor's own edition of Blavatsky's *The Secret
Doctrine*, built into an online Quiz sample: a workbook in `apps/quiz/samples/` with one tab,
and so one quiz, per stanza, chapter or part of a long one.

| Folder | Work | Tabs | Cards |
|---|---|---|---|
| `sd` | *The Secret Doctrine* (London 1888), abridged and edited as suggested by Rudolf Steiner: Volume I, Cosmogenesis (tabs 01 to 14), Volume II, Anthropogenesis (15 to 32) | 32 | 1,369 |

- **Source:** the edition's edited text, `SD1-edited.md` and `SD2-edited.md` (book.json's
  `volumes`). Blavatsky's text of 1888 is in the public domain; the selection, the editing and
  the notes are the editor's own, and the edition is not published yet. So its text stays out
  of the repository: `BLAVATSKY_EDITION`, in `tools/local.env` (git-ignored) or the
  environment, names the folder it is kept in, and `blavatsky.py` reads it from there.
  `build` needs only the cards; `tabs`, `outline`, `read`, `check` and `review` need the text.
- **`blavatsky.py`:** the commands of `tools/steiner/quiz.py` (`tabs`, `outline`, `read`,
  `check`, `review`, `build`) for the works here; run it without arguments for what they do.
- **Paragraphs:** the edited text's paragraphs, numbered from 1 in each tab. A quotation or
  a stanza's sloka is a paragraph, its lines joined with " / "; a footnote is a paragraph
  that starts "Footnote:"; a paragraph of 60 characters or less, a short footnote too, joins
  the one before it with " / "; headings and figures stand before the paragraph they head. The
  page marks of 1888 (⟨I 26⟩), the omission marks […] and the editor's rewrites ⟦ ⟧ stay
  in the text, for checking against the book, and are never asked about. The editor's notes
  at the end of each volume are left out. The numbers are for checking only and stay out
  of the workbook.
- **`book.json`:** the workbook's name, `public` (cards may use the text's words, so `check`
  does not point them out), `volumes` (the edited text's files, in the edition's folder) and
  the tabs: a tab's name (its quiz's name in the app, at most 31 characters), its volume
  (`vol`) and where it starts (`start`: text of the heading or paragraph it begins with, the
  first after the previous tab's start; `nth` for a later one). A tab runs to the next
  tab's start, or to the end of its volume.
- **`NN.tsv`:** a tab's cards, as in `tools/steiner`: question, answer, and the paragraph(s)
  the answer comes from ("12" or "12, 14"). Lines starting with # are comments.
- **Names decide the group:** "Blavatsky 1888 Secret Doctrine.xlsx" puts its quizzes in the
  group Blavatsky, 1888 Secret Doctrine (`sampleGroup` in `shared/quiz`), the year of the
  first print keeping the works in their order (*Isis Unveiled* would be 1877).
- **Checked twice**, as in `tools/steiner`: every tab is read against the text by someone
  other than its writer, with `blavatsky.py review`.
- **After a change in the edition** (a paragraph added, cut or split), a tab's paragraph
  numbers after it move: run `check` on that tab, and `review` it where the numbers no
  longer fit. A tab's `start` that is no longer found stops every command with its id.
- **After a change in the cards:** `blavatsky.py check sd`, `blavatsky.py build`, then
  regenerate the catalog (the command is in `SampleCatalogTest`'s comment). A card whose
  question or answer changes starts again without its progress.

## Writing cards

The rules of `tools/steiner/README.md` (Pick, Match, one answer per question, answers not
overlapping in a tab, answers alike in form), with these for *The Secret Doctrine*:

1. **Cover the text.** It is dense: every teaching it rests on, its terms and what they
   mean, the principles, planes, globes, Rounds and Races and their order, the beings and
   hierarchies by name and what they do, what corresponds to what, numbers and cycles, the
   symbols and what the text says they mean, the sources it cites for a point (the
   Commentaries, the Purânas, the Kabala, Plato) and the views it argues against. About one
   card for every 110 to 150 words, at most about 55 in a tab; fewer where it piles up
   quotations to make one point. A footnote gets a card only when it teaches something the
   text needs. Skip asides, polemics that make no point of their own, and lists of names
   that are only names.
2. **The book's words.** The text is in the public domain and the edition is the editor's, so
   cards may use its terms and short phrases ("the Mundane Egg", "the Lords of Wisdom"). But
   cards spell its words without accents, so that they can be typed: Brahma, Puranas,
   Svabhavat, Mahat, Phoebe (the edition has Brahmâ, Purânas, Svâbhâvat, Phœbe). `check`
   compares answers with the text without its accents.
3. **Ask what the text says**, in the edition as it stands, rewrites included: not what
   Theosophists, Steiner or later editions add. Name whose view it is when it is not the
   Secret Doctrine's own ("According to the Puranas, ...", "What does modern science hold
   ...?", "In the Commentary, ..."). Questions ask what the book says; they do not judge
   it. Nothing is left out for being sensitive or dated (the Races and peoples, the "Fall",
   the animals born of men): such claims get cards like any other, in the book's terms,
   named as the book's ("in the Secret Doctrine's account").
4. **A question stands alone.** It names its subject, and the stanza where it matters, with
   its volume ("In Stanza III of Cosmogenesis, ...", "In Stanza VI of Anthropogenesis,
   ..."), not "this" or "the second one", and has one clear answer.
5. **Short answers:** a term, name or phrase, up to about 8 words, at most 90 characters;
   lower case unless a name, no full stop, no yes or no.
6. **Each answer once in a tab**, and none that is also right for another question of the
   tab. Fohat, the Monad, Manas and the Lunar Pitris answer many questions: ask each of them
   once, and ask the other facts from the other side. A thing with several names in the
   book is one answer with both ("the Lipika, or Recorders").
