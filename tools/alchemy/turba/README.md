# Quizzes on the *Turba Philosophorum*

Questions and answers on the *Turba Philosophorum, or Assembly of the Sages*, one of the oldest alchemical books in Latin, in
which the Greek philosophers meet and speak in turn, built into the online Quiz sample
`Alchemy 1572 Turba Philosophorum.xlsx`: 8 quizzes, 368 cards.

## The text

- **Edition.** A. E. Waite's translation: *The Turba Philosophorum, or Assembly of the Sages, called also the Book of
  Truth in the Art and the Third Pythagorical Synod*, London, George Redway, 1896, from the longer of the two Latin
  versions, with the readings of the shorter in footnotes. Printed before 1931, it is in the public domain in the
  United States; Waite died in 1942, so in most other countries too. The cards are in our own words, and the workbook
  does not carry the text.
- **Source.** The plain text archive.org reads from a scan (`turbaphilosophor00gratiala`), fetched once into `cache/`
  (git-ignored). Another copy of the same edition (`cu31924012366088`) was compared with it word by word, and what the
  first garbles is mended in `book.json` under `misread`.
- **The year** 1572 is that of the collection it was first printed in (*Auriferae artis ... sive Turba Philosophorum*,
  Basel). Waite names the collections it stands in, but not their years, so this one is from general knowledge.
- **Left out:** the index.

## Where the book differs from the usual account

The cards ask the book's own account, named as the one's who gives it, and carry no correction. For whoever checks them, the
usual account here is from general knowledge, not looked up, unless a note of Waite's is named:

- Arisleus calls himself begotten of Pythagoras, and Pythagoras chief of the Prophets; an ancient gloss that Waite cites
  makes Arisleus the son of Abladus (tab 01). The cards ask both fathers. The usual account knows no such son.
- Democritus is the pupil of Lucas (01). His teacher is usually Leucippus.
- The sage quoted in the 63rd Dictum is Agadimon, as printed there (08). Waite's note to the 36th Dictum, where the name is
  printed Agadaimon, speaks of Agathodaimon.
- Obscure terms are asked as printed, the same in both copies: saven, Cambart, Atitos (03), the deathdealer (07). Only
  "mutal" in the 52nd Dictum has no card: Waite's list of unexplained words has "Murtal", so one of the two is probably a
  misprint.

## Files

- `../turba.py` reads the text, with the reader in `../antimony.py`; its commands are those of `tools/steiner/quiz.py`
  (see its docstring).
- `book.json`: the workbook's name, the source, the titles within the text, what the scan misreads, and the tabs. The
  book has 72 Dicta, most of them a page or two, so a tab holds several in order.
- `NN.tsv`: a tab's cards, a line each: question, answer, and the paragraphs that hold the answer, numbered through the
  whole book. The numbers change if the reader changes how it divides the text: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md`, and:

- **Who speaks.** A question names its sage, and the Dictum where the sage speaks more than once in the tab, since many
  Dicta say much the same.
- **Names** as the text has them (Eximenus, Iximidrus, Pandolfus): they are Greek names worn down on their way through
  Arabic. A card does not say whom scholars take them for unless Waite's note does.
- **Waite's notes** (`[Waite]`) are used for what he reports, a different reading of the shorter version or a parallel in
  the Greek alchemists, and named as his or his source's.
- **The work** is asked as what the sages say, never as chemistry; no card is a recipe to follow.
- **Three pairs of eyes.** A second reader, who had not seen the writing, compared every card with its paragraphs; a
  third read the cards the second had added or given a new answer.

Then `python3 -I tools/alchemy/turba.py check` and `build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
