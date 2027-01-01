"""Quizzes on The High History of the Holy Graal, the Old French Perlesvaus in Sebastian Evans's
translation (1898). The commands of tools/steiner/quiz.py, for this book; the folder highhistory
holds its book.json, which names the workbook, the source and the tabs. A card's "paragraphs" are
numbered from 1 in each tab.

  highhistory.py tabs                    the tabs, with titles, paragraphs, words and cards
  highhistory.py outline <tab>           a tab's paragraphs: number, words, first words
  highhistory.py read    <tab> [from[-to]]   their text
  highhistory.py check   [tab]           format, overlaps, and answers against their paragraphs
  highhistory.py review  <tab> [from]    each paragraph with its cards, and which have none
  highhistory.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's ebook 750, fetched once into highhistory/cache/ (git-ignored).
`build` needs only the cards."""
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "highhistory"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}
SHORT = 60          # a block of at most so many words (a line of dialogue) joins the paragraph before it,
FULL = 150          # as long as the two make no more than this together
LONG = 260          # a longer paragraph is cut at the ends of sentences, into pieces
PIECE = 170         # of about so many words

BRANCH = re.compile(r"BRANCH ([IVXL]+)\.")
TITLE = re.compile(r"(?:TITLE )?([IVXL]+)\.?(?: (.+))?")
LAST = "XXXV"


def roman(text):
    values = [{"I": 1, "V": 5, "X": 10, "L": 50}[letter] for letter in text]
    return sum(-a if a < b else a for a, b in zip(values, values[1:] + [0]))


def text_lines(source):
    """The book's lines from Evans's introduction to the end, without Project Gutenberg's pages."""
    path = CACHE / source.rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    lines = [line.rstrip() for line in path.read_text("utf-8-sig").replace("\r\n", "\n").split("\n")]
    return lines[lines.index("INTRODUCTION"):next(i for i, line in enumerate(lines) if line.startswith("End of Project"))]


def blocks(lines):
    """What stands between blank lines, each on one line."""
    block = []
    for line in lines + [""]:
        if line:
            block.append(line)
        elif block:
            yield re.sub(r"\s+", " ", " ".join(block)).strip()
            block = []


def pieces(text):
    """A long paragraph cut at the ends of sentences."""
    size = len(text.split())
    if size <= LONG:
        return [text]
    goal = size / max(2, round(size / PIECE))
    found, piece = [], []
    for sentence in re.split(r"(?<=[.!?\"])\s+(?=[A-Z\"])", text):
        if piece and len(" ".join(piece).split()) + len(sentence.split()) / 2 > goal:
            found.append(" ".join(piece))
            piece = []
        piece.append(sentence)
    if found and len(" ".join(piece).split()) < SHORT / 2:
        piece = [found.pop(), *piece]
    return found + [" ".join(piece)]


def add(paragraphs, text):
    """A block of the text: a short one joins the paragraph before it, " / "."""
    size = len(text.split())
    if paragraphs and size <= SHORT and size + len(paragraphs[-1].split()) <= FULL:
        paragraphs[-1] += " / " + text
    else:
        paragraphs += pieces(text)


def book(source):
    """The book's titles by name ("VI.12"; "VI.0" is what stands before a branch's first title), each
    a list of paragraphs; also "Introduction" (Evans's own) and "Conclusion" (the author's)."""
    found = {"Introduction": []}
    name, branch, number = "Introduction", "", 0
    for text in blocks(text_lines(source)):
        start, heading = BRANCH.fullmatch(text), TITLE.fullmatch(text)
        if name == "Introduction" and text == "INTRODUCTION":
            continue
        if text == "ENDNOTES:":                 # editions and shelf marks; one note is a later editor's
            name = ""
        elif start:
            branch, number, name = start.group(1), 0, f"{start.group(1)}.0"
            found[name] = []
        elif branch and heading and number <= roman(heading.group(1)) <= number + 2:
            # XI stands twice for XI and XII in two branches; VI.3 and XX.4 have lost their headings.
            number = max(number + 1, roman(heading.group(1)))
            name = f"{branch}.{number}"
            found[name] = []
            if heading.group(2):
                add(found[name], heading.group(2))
        elif text == "THE AUTHOR'S CONCLUSION":
            name = "Conclusion"
            found[name] = []
        elif name and text != "INCIPIT.":
            add(found[name], text)
    return {name: paragraphs for name, paragraphs in found.items() if paragraphs}


def parts(names, entries):
    """The titles of a tab's entries: "XI" a whole branch, "VI.1-13" some of its titles, or a name."""
    for entry in entries:
        branch, _, span = entry.partition(".")
        if entry in names:
            yield entry
        elif not span:
            chosen = [name for name in names if name.startswith(f"{branch}.")]
            assert chosen, entry
            yield from chosen
        else:
            first, last = (int(n) for n in span.split("-"))
            yield from (name for n in range(first, last + 1) if (name := f"{branch}.{n}") in names)


books, pages = {}, {}


def page(data, tab):
    """A tab's text: its titles, numbered through from 1."""
    if tab["id"] not in pages:
        source = data["source"]
        if source not in books:
            books[source] = book(source)
        found = pages[tab["id"]] = quiz.Page()
        for name in parts(books[source], tab["parts"]):
            branch, _, number = name.partition(".")
            heading = f"Branch {branch}, " + (f"title {number}" if number != "0" else "opening") if number else name
            found.headings.setdefault(len(found.paragraphs) + 1, []).append(heading)
            found.paragraphs += books[source][name]
    return pages[tab["id"]]


quiz.page = page


def tabs(data):
    total = [0, 0]
    for tab in data["tabs"]:
        paragraphs = page(data, tab).paragraphs
        words = sum(len(text.split()) for text in paragraphs)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} {', '.join(tab['parts']):34} ¶1-{len(paragraphs)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")
    used = [name for tab in data["tabs"] for name in parts(books[data["source"]], tab["parts"])]
    print("in no tab, or in two:", sorted(name for name in books[data["source"]] if used.count(name) != 1) or "none")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "tabs":
        tabs(quiz.book(BOOK))
    elif command == "build":
        quiz.build(quiz.book(BOOK))
    else:
        quiz.main(command, BOOK, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")
