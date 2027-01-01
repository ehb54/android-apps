"""Quizzes on Nicholas Flamel's Exposition of the Hieroglyphical Figures, in the English
translation of 1624 by Eirenaeus Orandus, reprinted at Bath in 1890. The commands of
tools/steiner/quiz.py, for this book; the folder flamel holds its book.json, which names the
workbook, the source, the text's sections and the tabs. A card's "paragraphs" are numbered from
1 in each tab.

  flamel.py tabs                    the tabs, with paragraphs, words and cards
  flamel.py outline <tab>           a tab's paragraphs: number, words, first words
  flamel.py read    <tab> [from[-to]]   their text
  flamel.py check   [tab]           format, overlaps, and answers against their paragraphs
  flamel.py review  <tab> [from]    each paragraph with its cards, and which have none
  flamel.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is archive.org's reading of the Wellcome Library's copy, fetched once into flamel/cache/
(git-ignored), read as splendor.py reads its own. `build` needs only the cards."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import splendor  # noqa: E402

if __name__ == "__main__":
    splendor.main("flamel", sys.argv[1:], __doc__)
