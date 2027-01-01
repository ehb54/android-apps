"""Quizzes on Peredur the Son of Evrawc, from Lady Charlotte Guest's Mabinogion. The commands of
tools/steiner/quiz.py, for this tale; the folder peredur holds its book.json, which names the workbook,
the source and the tabs. A card's "paragraphs" are numbered through the whole tale, from 1.

  peredur.py tabs                    the tabs, with paragraphs, words and cards
  peredur.py outline <tab>           a tab's paragraphs: number, words, first words
  peredur.py read    <tab> [from[-to]]   their text
  peredur.py check   [tab]           format, overlaps, and answers against their paragraphs
  peredur.py review  <tab> [from]    each paragraph with its cards, and which have none
  peredur.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's ebook 5160, fetched once into peredur/cache/ (git-ignored).
`build` needs only the cards."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import malory  # noqa: E402

TALE, NEXT = "PEREDUR THE SON OF EVRAWC", "GERAINT THE SON OF ERBIN"


def book(source):
    """The tale: its heading and its paragraphs, the long ones in pieces."""
    texts = list(malory.blocks(malory.text_lines("peredur", source)))
    tale = texts[texts.index(TALE) + 1:texts.index(NEXT)]
    return {"Peredur": ("Peredur the Son of Evrawc", [piece for text in tale for piece in malory.pieces(text)])}


if __name__ == "__main__":
    malory.run("peredur", __doc__, book)
