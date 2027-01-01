"""Quizzes on the Turba Philosophorum, or Assembly of the Sages. The commands of
tools/steiner/quiz.py, for this book; the folder turba holds its book.json, which names the
workbook, the source and the tabs. A card's "paragraphs" are the paragraphs of the whole
book, numbered through.

  turba.py tabs                    the tabs, with paragraphs, words and cards
  turba.py outline [tab]           paragraphs: number, words, first words (all without a tab)
  turba.py read    <tab> [from[-to]]   their text
  turba.py check   [tab]           format, overlaps, and answers against their paragraphs
  turba.py review  <tab> [from]    each paragraph with its cards, and which have none
  turba.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)
  turba.py differ                  where the scan's reading and another copy's differ

The text is archive.org's reading of a scan of A. E. Waite's translation (London: George
Redway, 1896), fetched once into turba/cache/ (git-ignored). A paragraph that begins "[Waite]"
is a footnote of the translator's, after the paragraph it belongs to. `build` needs only the
cards. The reader itself is in antimony.py."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from antimony import NUMBER, Scan  # noqa: E402

# The line over a page, with its number on either side, however the scan reads them.
OVER = re.compile(rf"(?:(?:{NUMBER}) )?T\S*e Tu?\S*rb\S*,? P\S+(?: um\.?)?[.,]?(?: (?:{NUMBER}))?|(?:\S{{1,4}} )?Preface\.(?: \S{{1,4}})?")
SCAN = Scan("turba", OVER, lambda page: "Waite", 43)

if __name__ == "__main__":
    SCAN.main()
