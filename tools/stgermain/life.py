"""Quizzes on Isabel Cooper-Oakley's The Comte de St. Germain: The Secret of Kings (Milan, 1912):
the foreword and preface, eight chapters and seven appendices of letters and documents. The
commands of tools/steiner/quiz.py, for this book; the folder life holds its book.json, which
names the workbook, the sources and the tabs. A card's "paragraphs" are numbered from 1 in each
tab; a chapter's footnotes stand after it.

  life.py tabs                    the tabs, with paragraphs, words and cards
  life.py outline <tab>           a tab's paragraphs: number, words, first words
  life.py read    <tab> [from[-to]]   their text
  life.py check   [tab]           format, overlaps, and answers against their paragraphs
  life.py review  <tab> [from]    each paragraph with its cards, and which have none
  life.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is archive.org's reading of a later re-typing, and for the foreword and the preface,
which that leaves out, its reading of a library's copy of the book; both are fetched once into
life/cache/ (git-ignored)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pages  # noqa: E402

BOOK = "life"
quiz = pages.quiz

stretches = {}


def stretch(data, name):
    """The paragraphs of one of book.json's stretches: from the line after "start" up to "until",
    in the text that "source" names."""
    if name not in stretches:
        part = data["stretches"][name]
        lines = pages.lines(BOOK, data["sources"][part.get("source", "text")])
        first = pages.place(lines, part["start"]) + 1
        last = pages.place(lines, part["until"])
        found = [line for line in lines[first:last] if line not in data["dropped"]]
        if "Footnotes" in found:
            at = found.index("Footnotes")
            texts = pages.paragraphs(found[:at]) + notes(found[at + 1:])
        else:
            texts = pages.paragraphs(found)
        stretches[name] = [pages.corrected(text, data["misread"]) for text in texts]
    return stretches[name]


def notes(lines):
    """A chapter's footnotes, one paragraph: "p. 4, note 1: ... / p. 5, note 1: ..."."""
    found = []
    for line in lines:
        number = re.match(r"(\d+):(\d) (.*)", line)
        if number:
            found.append(f"p. {number.group(1)}, note {number.group(2)}: {number.group(3)}")
        elif line and not pages.MARK.fullmatch(line):
            found[-1] = pages.join([found[-1], line])
    return ["[Footnotes] " + " / ".join(found)]


def page(data, tab):
    """A tab's text: its stretches one after another, their paragraphs numbered through."""
    whole = quiz.Page()
    for name in tab["stretches"]:
        whole.headings[len(whole.paragraphs) + 1] = [data["stretches"][name]["title"]]
        whole.paragraphs += stretch(data, name)
    return whole


if __name__ == "__main__":
    pages.run(BOOK, page, __doc__)
