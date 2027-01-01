"""Quizzes on what Rudolf Steiner says of Parzival and the Grail, gathered from several volumes
of the complete edition. The commands of tools/steiner/quiz.py; the folder steiner holds its
book.json, whose tabs name their passages as tools/steiner/topics does ("page.html#12-18" are
paragraphs 12 to 18 of a page), and the cards. A card's "paragraphs" are numbered from 1 in each tab.

  steiner.py tabs                    the tabs, with passages, paragraphs, words and cards
  steiner.py outline <tab>           a tab's paragraphs: number, words, first words
  steiner.py read    <tab> [from[-to]]   their text
  steiner.py check   [tab]           format, overlaps, answers against their paragraphs, and
                                     questions that the volumes' own quizzes ask already
  steiner.py review  <tab> [from]    each paragraph with its cards, and which have none
  steiner.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The translations on the Rudolf Steiner Archive are not ours to copy: pages are read into memory
and never saved. `build` needs only the cards."""
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
STEINER = HERE.parent / "steiner"
sys.path.insert(0, str(STEINER))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "steiner"


def load(data, tabs):
    """The tabs' pages, a few at a time rather than one by one."""
    pages = [name.partition("#")[0] for tab in tabs for name in tab["page"].split()]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(quiz.load, dict.fromkeys(urllib.parse.urljoin(data["base"], name) for name in pages)))


def repeated(data, tabs):
    """Questions that a quiz in tools/steiner asks word for word, printed; returns their number."""
    asked = {quiz.plain(line.split("\t")[0]): path for path in STEINER.glob("*/*.tsv")
             for line in path.read_text().splitlines() if line and not line.startswith("#")}
    found = [(row[0], asked[quiz.plain(row[0])]) for tab in tabs for row in quiz.cards(data, tab)
             if quiz.plain(row[0]) in asked]
    for question, path in found:
        print(f"  ERROR asked already in {path.parent.name}/{path.name}: {question}")
    return len(found)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    command, rest = sys.argv[1], sys.argv[2:]
    data = quiz.book(BOOK)
    if command == "build":
        quiz.build(data)
    else:
        tabs = [quiz.find(data, rest[0])] if rest else data["tabs"]
        load(data, tabs)
        quiz.main(command, BOOK, *rest)
        if command == "check":      # it has left by now if a card had an error
            if repeated(data, tabs):
                sys.exit(1)
            print("no problems found")
