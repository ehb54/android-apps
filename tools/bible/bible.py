"""Quizzes on books of the King James Bible: the commands of tools/steiner/quiz.py,
for the books here. Each book is a folder (matthew) whose book.json names its
workbook and its tabs, one chapter each, read from eBible.org; a card's
"paragraphs" are its verses.

  bible.py tabs    <book>             the chapters, with verses, words and cards
  bible.py outline <book> <tab>       a chapter's verses: number, words, first words
  bible.py read    <book> <tab> [from[-to]]   their text
  bible.py check   <book> [tab]       format, overlaps, and answers against their verses
  bible.py review  <book> <tab> [from]    each verse with its cards, and which verses have none
  bible.py build   [book ...]         the workbooks, in apps/quiz/samples (then regenerate the catalog)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = Path(__file__).parent

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    quiz.main(*sys.argv[1:])
