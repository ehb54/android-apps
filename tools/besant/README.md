# Quizzes on Annie Besant's *Esoteric Christianity*

Questions and answers on *Esoteric Christianity, or The Lesser Mysteries*, one quiz per chapter (the
long third chapter is two), built into an online Quiz sample in the
group Besant.

| Folder | Text | Quizzes | Cards |
|---|---|---|---|
| `christianity` | Annie Besant, *Esoteric Christianity, or The Lesser Mysteries*, 1901; second edition, 1905: foreword, 14 chapters and afterword | 15 | 659 |

- **Rights.** Published in London and Benares in 1901 and in New York in 1902, so in the public domain
  in the United States; Besant died in 1933. The cards are in our own words, and the workbook does not
  carry the text to read.
- **Source.** Project Gutenberg's ebook 26938, a transcription of the second edition (The Theosophical
  Publishing Society, London and Benares, 1905). Compared word by word with archive.org's readings of the
  first edition (1901, `b24885939`) and the New York one (1902, `esotericchristia00besa`), it differs
  from both in one phrase ("In the fifteenth century" was "In the two following centuries") and in two
  verb forms ("hath" for "has", "become" for "becomes").
- **Left out:** the mottoes before the foreword and the index.

## Files

- `besant.py` reads the book, with the reader of `tools/kybalion`; its commands are those of
  `tools/steiner/quiz.py` (see its docstring): `tabs`, `outline`, `read`, `check`, `review`, `build`.
- `christianity/book.json` names the workbook, the ebook and the tabs: a chapter each, the foreword with
  the first and the afterword with the last.
- `christianity/NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer,
  numbered from 1 in each chapter. A paragraph's footnotes stand at its end, as `[Note 14: ...]`.
- `cache/` (git-ignored) keeps the ebook, fetched once.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Whose words they are.** Besant quotes the Church Fathers, Scripture, the Upanishads and the scholars
  of her day at length. A question names the one quoted ("Clement of Alexandria", "Origen", "Paul"), and
  asks a view she quotes only to reject as that holder's.
- **Whose claim it is.** The quiz asks what the book says; it does not settle whether Jesus was born in
  105 B.C. A claim that scholarship rejects or doubts is asked as Besant's or her source's.
- **Names** have their usual spelling (Thomas à Kempis), not the plain ASCII of the ebook.
- **Read twice.** A second reader who had not seen the writing compared every card with the text.

## Where the book differs from the usual account

From general knowledge, not looked up. The cards ask the book's account, name whose it is, and carry no
correction of ours.

- **Dates and centuries:** Giordano Bruno and Paracelsus in the fifteenth century (the printings of 1901
  and 1902 have "the two following centuries"), Hugo of St. Victor and Bernard of Clairvaux in the
  eleventh; Maximus the Confessor's death in 622, Saadjah Gaon's in 940; Clement as head of the school of
  Alexandria in 189; the Bhagavad Gita nearly three thousand years before Jesus.
- **Who and what:** Valentinus as the author of the Pistis Sophia; Plotinus in ecstasy three times;
  Dr. McLeod Campbell's book as *On the Atonement*; ashes as part of the rite of Penance.
- **Feasts, from Williamson's *The Great Law* or beside it:** Pope Julius I settling the date of Christmas
  in 337; the fires called Baaltinne on 25th December; the crucified figure ordained by the sixth synod
  of Constantinople, about 680; Tammuz mourned at the spring equinox.
- **Not asked:** the dates given for Plotinus in a footnote ("204-206 A.D."), a passing parenthesis.

Then `python3 -I tools/besant/besant.py build`, and regenerate the catalog (`apps/quiz/DESIGN.md`).
