"""Quizzes on Edward Bulwer-Lytton's novel Zanoni (1842). The commands of
tools/steiner/quiz.py, for this book; the folder zanoni holds its book.json, which names the
workbook, the source and the tabs. A card's "paragraphs" are numbered from 1 in each tab.

  zanoni.py tabs                    the tabs, with chapters, paragraphs, words and cards
  zanoni.py outline <tab>           a tab's paragraphs: number, words, first words
  zanoni.py read    <tab> [from[-to]]   their text
  zanoni.py check   [tab]           format, overlaps, and answers against their paragraphs
  zanoni.py review  <tab> [from]    each paragraph with its cards, and which have none
  zanoni.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's ebook 2664, fetched once into zanoni/cache/ (git-ignored).
`build` needs only the cards."""
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "zanoni"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}
SHORT = 60          # a block of at most so many words (a line of dialogue) joins the paragraph before it,
FULL = 130          # as long as the two make no more than this together

# The parts that are not chapters, by the line each starts after; "" is one that is left out.
FRONT = [
    ("DEDICATORY EPISTLE First prefixed to the Edition of 1845", "Dedicatory epistle (1845)"),
    ("INTRODUCTION.", ""),                      # by W.M., the editor of the American edition used here
    ("PREFACE TO THE EDITION OF 1853.", "Preface to the edition of 1853"),
    ("INTRODUCTION.", "Introduction (1842)"),
    ("ZANONI.", ""),
]
CHAPTER = re.compile(r"CHAPTER (\d)\.([IVX]+)\.")
PART = re.compile(r"BOOK [IVX]+\. -- (.+)")


def text_lines(source):
    """The book's lines, without the publisher's and Project Gutenberg's pages around them."""
    path = CACHE / source.rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    lines = [line.rstrip() for line in path.read_text("utf-8-sig").replace("\r\n", "\n").split("\n")]
    return lines[lines.index(FRONT[0][0]):next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))]


def blocks(lines):
    """What stands between blank lines: a list of lines each."""
    block = []
    for line in lines + [""]:
        if line:
            block.append(line)
        elif block:
            yield block
            block = []


def clean(block):
    return re.sub(r"\s+", " ", " ".join(block).replace("_", "")).strip()


def book(source):
    """The book's parts by name ("1.IV", "Note"): each a heading and its paragraphs. A chapter's
    mottoes are one paragraph, "[Motto] ..."; short blocks join the paragraph before them, " / "."""
    found, front, name, part = {}, list(FRONT), None, ""
    for block in blocks(text_lines(source)):
        text = clean(block)
        chapter = CHAPTER.match(text)
        if front and text == front[0][0]:
            name = front.pop(0)[1]
            found[name] = (name, [])
        elif PART.fullmatch(text):
            part, name = text, f"{text.split('.')[0]}"
            found[name] = (text, [])
        elif chapter:
            name = f"{chapter.group(1)}.{chapter.group(2)}"
            found[name] = (f"{part.split('.')[0]}, chapter {chapter.group(2)}", [])
        elif text == "NOTE.":
            name = "Note"
            found[name] = ("Note, and \"Zanoni Explained\"", [])
        elif not re.fullmatch(r"[.* ]+", text):
            paragraphs = found[name][1]
            size = len(text.split())
            # One paragraph of the story is set in like a motto.
            motto = block[0].startswith("     ") and not text.startswith("Zanoni followed the young Neapolitan")
            if motto and not paragraphs:
                paragraphs.append(f"[Motto] {text}")
            elif motto and paragraphs[-1].startswith("[Motto]") and len(paragraphs) == 1:
                paragraphs[-1] += " / " + text
            elif (paragraphs and size <= SHORT and not paragraphs[-1].startswith("[Motto]")
                  and size + len(paragraphs[-1].split()) <= FULL):
                paragraphs[-1] += " / " + text
            else:
                paragraphs.append(text)
    return found


books, pages = {}, {}


def page(data, tab):
    """A tab's text: its chapters, numbered through from 1."""
    if tab["id"] not in pages:
        source = data["source"]
        if source not in books:
            books[source] = book(source)
        found = pages[tab["id"]] = quiz.Page()
        for name in tab["parts"]:
            heading, paragraphs = books[source][name]
            found.headings.setdefault(len(found.paragraphs) + 1, []).append(heading)
            found.paragraphs += paragraphs
    return pages[tab["id"]]


quiz.page = page


def tabs(data):
    total = [0, 0]
    for tab in data["tabs"]:
        paragraphs = page(data, tab).paragraphs
        words = sum(len(text.split()) for text in paragraphs)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        parts = tab["parts"] if len(tab["parts"]) < 3 else [tab["parts"][0], "to", tab["parts"][-1]]
        print(f"{tab['id']:4} {tab['name']:31} {' '.join(parts):24} ¶1-{len(paragraphs)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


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
