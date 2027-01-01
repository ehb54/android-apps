"""Quizzes on Annie Besant's Esoteric Christianity, or The Lesser Mysteries (London, 1901). The
commands of tools/steiner/quiz.py, for this book; its folder (christianity) has a book.json
that names the workbook, the source and the tabs; a card's "paragraphs" are the text's
paragraphs, numbered from 1 in each tab, each with its footnotes at its end.

  besant.py tabs    <book>                 the tabs, with paragraphs, words and cards
  besant.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  besant.py read    <book> <tab> [from[-to]]   their text
  besant.py check   <book> [tab]           format, overlaps, and answers against their paragraphs
  besant.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  besant.py build   [book ...]             the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's, fetched once into cache/ (git-ignored); the reader is
tools/kybalion's."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "kybalion"))
import kybalion  # noqa: E402

kybalion.quiz.HERE = HERE

if __name__ == "__main__":
    kybalion.main(__doc__)
