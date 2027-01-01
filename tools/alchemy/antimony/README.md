# Quizzes on *The Triumphal Chariot of Antimony*

Questions and answers on Basil Valentine's *Triumphal Chariot of Antimony* (*Triumph-Wagen Antimonii*, Leipzig,
1604) with the commentary of the physician Theodore Kerckringius, built into the online Quiz sample
`Alchemy 1604 Chariot of Antimony.xlsx`: 11 quizzes, 407 cards.

## The text

- **Edition.** A. E. Waite's: *The Triumphal Chariot of Antimony, by Basilius Valentinus, with the Commentary of
  Theodore Kerckringius*, "being the Latin version published at Amsterdam in the year 1685 translated into English,
  with a biographical preface", London, James Elliott and Co., 1893. Printed before 1931, it is in the public domain in
  the United States; Waite died in 1942, so in most other countries too. The cards are in our own words, and the
  workbook does not carry the text.
- **Source.** The plain text archive.org reads from a scan (`triumphalchariot00basirich`), fetched once into `cache/`
  (git-ignored). Another copy of the same edition (`triumphalchariot00basi`) was compared with it word by word, and
  what the first garbles is mended in `book.json` under `misread`.
- **The year.** Waite's preface gives 1604 for the first printing, by Johann Thölde (*Thoelde*), and holds that Basil,
  if he lived, wrote about 1500. It weighs, and leaves open, whether the monk of Erfurt ever existed.
- **Left out:** the index, the publisher's advertisements, the Latin verses to Thölde and Kerckringius's string of
  titles for the adepts he dedicates the book to.

## Where the book differs from the usual account

The cards ask the book's own account, named as the one's who gives it, and carry no correction. For whoever checks them, the
usual account here is from general knowledge, not looked up:

- Kerckringius gives the first substance of all things as the Water of Anaxagoras and the Fire of Empedocles (tab 11).
  Water is usually Thales's, fire Heraclitus's; Anaxagoras is known for the Mind and Empedocles for the four elements.
- Basil has salt-armoniac named after Armenia (07). It is usually derived from the temple of Ammon in Egypt.
- Basil says that Spaniards and Italians cannot brew beer, and in Germany only a few on the Rhine (03). Germany's
  brewing is usually held to be older and more widespread.
- Basil gives Antimony's black among the precious stones as granite (06), which is not usually counted as one.
- Basil has lead called Regulus because the King of Antimony grows heavier when melted with salt of Saturn (10). Regulus
  is usually the metal part that sinks to the bottom of the crucible.

## Files

- `../antimony.py` reads the text; its commands are those of `tools/steiner/quiz.py` (see its docstring). The class
  `Scan` in it also serves `../turba.py`.
- `book.json`: the workbook's name, the source, the titles within the text, what the scan misreads, and the tabs. The
  book has no chapters, only a preface, a dedication, the treatise, an appendix and the part on the Fire Stone, so a
  tab is a stretch of paragraphs on one subject.
- `NN.tsv`: a tab's cards, a line each: question, answer, and the paragraphs that hold the answer, numbered through the
  whole book. The numbers change if the reader changes how it divides the text: check every card then.

## Writing and checking cards

By the rules of `tools/steiner/README.md`, and:

- **Whose words.** The treatise is Basil's; a paragraph that begins `[Kerckringius]` is a footnote of the commentary, and
  its cards name Kerckringius. `[Waite]` marks a note to the preface of 1893. Kerckringius's dedication and address to
  the reader come with Waite's preface in tab 01.
- **Medicines** are asked as what Basil or Kerckringius claims, never as cures. No card is a dosage or a recipe to
  follow: antimony is a poison.
- **Nothing is left out** for being sensitive, dated or offensive; it is asked in the book's terms, as the book's.
- **Three pairs of eyes.** A second reader, who had not seen the writing, compared every card with its paragraphs; a
  third read the cards the second had added or given a new answer.

Then `python3 -I tools/alchemy/antimony.py check` and `build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
