# Quizzes on Flamel's Hieroglyphical Figures

Questions, in our own words, on *Nicholas Flammel, his Exposition of the Hieroglyphicall Figures which he
caused to bee painted upon an Arch in St. Innocents Church-yard, in Paris*. Built with
`tools/steiner/quiz.py`, whose README has the rules for writing and checking cards; the reader is
`../splendor.py`'s.

## The text

The English translation by "Eirenaeus Orandus", London 1624 (printed by T. S. for Thomas Walsley), in the
reprint of Robert H. Fryar, Bath 1890, one hundred copies: archive.org `b24887092`, the Wellcome Library's
copy. It is in the public domain.

- The scan's reading is poor; `book.json` lists some 550 mends. Where it was garbled, a second setting of the
  same translation (`nicolas-flamel-exposition-of-the-hieroglyphical-figures-16421`) helped to make out the
  words; the two were then compared word by word. Nothing else is taken from that one, which is modern.
- The reprint's own list of errata is followed: on the first of the "seventh leaves" of Abraham's book
  there is a rod with serpents, not a virgin.
- The French original appeared in *Trois traitez de la philosophie naturelle*, Paris 1612, the year in the
  workbook's name. Historians doubt that the scrivener Flamel wrote it, so his life, his journey and his
  gold are asked as what he tells.
- `cache/` holds the text and is git-ignored. The book's text is not in the repository or the workbook.

## The quizzes

`Alchemy 1612 Flamel's Figures.xlsx`, 273 cards in six tabs: his life and the book of Abraham the Jew (01, 45 cards), Santiago,
the work and the arch (02, 38), the figures' theological meaning and the vessel (03, 43), and the philosophical
meaning figure by figure (04 to 06: 54, 47 and 46). Every card was read by a second reader against its text, and
the cards that reading added or changed once more by another.

Left out: W. W. Westcott's preface of 1889, Fryar's note to the subscribers and his footnote on Cardinal Richelieu; and
the name of a town (Bologne or Cologne) that the two settings give differently.

## Where the book differs from the usual account

The cards ask what Flamel says, as his account, and carry no correction. The usual account is given here from
general knowledge; it was not looked up.

- Theseus sows the serpent's teeth (04); the myth usually has Cadmus or Jason.
- The introduction opens in the year 1399 (01) and says further on that it was written at the end of 1413 (02). Both are asked.
- Flamel and Master Canches take ship at "Sansom" (02), as both settings spell it; the port is not identified.

## Commands

    python3 -I tools/alchemy/flamel.py tabs | outline NN | read NN | review NN | check | build

`build` writes the workbook to `apps/quiz/samples/`; then the catalog is regenerated (`apps/quiz/DESIGN.md`).
