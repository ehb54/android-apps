"""Quizzes on Malory's quest of the Sangreal: Le Morte d'Arthur, Books XIII to XVII. The commands of
tools/steiner/quiz.py, for this book; the folder malory holds its book.json, which names the workbook,
the source and the tabs. A card's "paragraphs" are numbered from 1 in each tab.

  malory.py tabs                    the tabs, with chapters, paragraphs, words and cards
  malory.py outline <tab>           a tab's paragraphs: number, words, first words
  malory.py read    <tab> [from[-to]]   their text
  malory.py check   [tab]           format, overlaps, and answers against their paragraphs
  malory.py review  <tab> [from]    each paragraph with its cards, and which have none
  malory.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's ebook 1252 (volume 2 of two), fetched once into malory/cache/
(git-ignored). `build` needs only the cards. peredur.py and ritual.py use what is shared from here."""
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
AGENT = {"User-Agent": "quiz-tools"}
LONG = 220          # a paragraph of more words than this is cut at the ends of sentences,
PIECE = 130         # into pieces of at least so many


def text_lines(name, source):
    """An ebook's lines, without Project Gutenberg's own pages around them."""
    path = HERE / name / "cache" / source.rpartition("/")[2]
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    lines = [line.rstrip() for line in path.read_text("utf-8-sig").replace("\r\n", "\n").split("\n")]
    first, last = (next(i for i, line in enumerate(lines) if line.startswith(f"*** {word} OF"))
                   for word in ("START", "END"))
    return lines[first + 1:last]


def blocks(lines):
    """What stands between blank lines, a string each."""
    block = []
    for line in lines + [""]:
        if line:
            block.append(line)
        elif block:
            text = re.sub(r"\s+", " ", " ".join(block).replace("_", "")).strip()
            block = []
            if text.strip("* "):        # not a row of stars
                yield text


def pieces(text):
    """A paragraph, in several pieces if it is a long one, so that a card's number leads to its place."""
    found, piece = [], ""
    sentences = re.split(r"(?<=[.?!])(?<!Mr\.)(?<!Dr\.)\s+(?=[“‘(]?[A-Z])|(?<=[.?!][”’])\s+(?=[“‘(]?[A-Z])", text)
    if len(text.split()) <= LONG:
        return [text]
    for sentence in sentences:
        piece = f"{piece} {sentence}".strip()
        if len(piece.split()) >= PIECE:
            found.append(piece)
            piece = ""
    if piece and found and len(piece.split()) < PIECE // 2:
        found[-1] += " " + piece
    elif piece:
        found.append(piece)
    return found


def book(source):
    """The quest's chapters by name ("13.IV"): each a heading and its paragraphs."""
    found, number, name = {}, None, None
    for text in blocks(text_lines("malory", source)):
        heading = re.fullmatch(r"(BOOK|CHAPTER) ([XVI]+)\.(.*)", text)
        if text.startswith("Explicit liber") or text.startswith("Here endeth"):
            name = None
        elif heading and heading.group(1) == "BOOK":
            number, name = heading.group(2), None
        elif heading and number in NUMBERS:         # the contents come first, and are overwritten
            name = f"{NUMBERS[number]}.{heading.group(2)}"
            found[name] = (f"Book {number}, chapter {heading.group(2)}.{heading.group(3)}", [])
        elif name and number in NUMBERS:
            found[name][1].extend(pieces(text))
    return found


NUMBERS = {"XIII": 13, "XIV": 14, "XV": 15, "XVI": 16, "XVII": 17}


def run(name, doc, chapters):
    """The command line of a book: `chapters` gives its parts by name, each a heading and its paragraphs."""
    texts, pages = {}, {}

    def page(data, tab):
        """A tab's text: its parts, numbered through from 1."""
        if tab["id"] not in pages:
            if not texts:
                texts.update(chapters(data["source"]))
            found = pages[tab["id"]] = quiz.Page()
            for part in tab["parts"]:
                heading, paragraphs = texts[part]
                found.headings.setdefault(len(found.paragraphs) + 1, []).append(heading)
                found.paragraphs += paragraphs
        return pages[tab["id"]]

    quiz.page = page
    if len(sys.argv) < 2:
        sys.exit(doc)
    command, rest = sys.argv[1], sys.argv[2:]
    data = quiz.book(name)
    if command == "tabs":
        total = [0, 0]
        for tab in data["tabs"]:
            numbers = quiz.covered(data, tab)
            words = sum(len(page(data, tab).paragraphs[n - 1].split()) for n in numbers)
            rows = len(quiz.cards(data, tab))
            total = [total[0] + words, total[1] + rows]
            parts = tab["parts"] if len(tab["parts"]) < 3 else [tab["parts"][0], "to", tab["parts"][-1]]
            print(f"{tab['id']:3} {tab['name']:31} {' '.join(parts):18} "
                  f"¶{numbers[0]}-{numbers[-1]}, {words} words, {rows} cards")
        print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")
    elif command == "build":
        quiz.build(data)
    else:
        quiz.main(command, name, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")


if __name__ == "__main__":
    run("malory", __doc__, book)
