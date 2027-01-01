"""Quizzes on Wolfram von Eschenbach's Parzival in Jessie L. Weston's English verse (1894). The
commands of tools/steiner/quiz.py, for this book; the folder parzival holds its book.json, which
names the workbook, the two volumes and the tabs. A card's "paragraphs" are numbered from 1 in each tab.

  parzival.py tabs                    the tabs, with their parts, paragraphs, words and cards
  parzival.py outline <tab>           a tab's paragraphs: number, words, first words
  parzival.py read    <tab> [from[-to]]   their text
  parzival.py check   [tab]           format, overlaps, and answers against their paragraphs
  parzival.py review  <tab> [from]    each paragraph with its cards, and which have none
  parzival.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's ebooks 47297 and 47298, fetched once into parzival/cache/
(git-ignored). `build` needs only the cards."""
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "parzival"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}
SHORT, FULL, LONG = 70, 130, 150    # words: a stanza under SHORT joins the one before it if the two make no
PIECE = 100                         # more than FULL; one over LONG is cut into pieces of about PIECE
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI".split()


def text_lines(source):
    """A volume's lines, without the pages Project Gutenberg and the printers put around it."""
    path = CACHE / source.rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    lines = [line.rstrip() for line in path.read_text("utf-8-sig").replace("\r\n", "\n").split("\n")]
    first = next(i for i, line in enumerate(lines) if line.startswith("*** START OF"))
    last = next(i for i, line in enumerate(lines) if "Printed by T. and A. CONSTABLE" in line)
    return lines[first + 1:last]


def clean(text):
    return re.sub(r"\s+", " ", text.replace("_", "")).strip()


def stanzas(lines):
    """A Book's verses: a list of stanzas, each a list of (line number, line). A printed line starts four
    spaces in and runs on eight spaces in; every fifth line has its number at the right edge."""
    found, number = [[]], 0
    for line in lines:
        if not line:
            if found[-1]:
                found.append([])
            continue
        body, printed = re.fullmatch(r"(.*?)(?:\s{3,}(\d+))?", line).groups()
        if re.match(r" {4}\S", line):
            number += 1
            found[-1].append([number, body.strip()])
        elif found[-1]:
            found[-1][-1][1] += " " + body.strip()
        else:                               # a run-on line after a page break
            found.pop()
            found[-1][-1][1] += " " + body.strip()
        if printed and 0 < abs(int(printed) - number) < 3:      # more than that is a misprint
            number = found[-1][-1][0] = int(printed)
    return [stanza for stanza in found if stanza]


def size(lines):
    return sum(len(line.split()) for _, line in lines)


def verse(lines):
    """A Book's paragraphs: (first line, last line, text), by stanza, short ones joined and long ones cut
    after a line that ends a sentence."""
    blocks = []
    for stanza in stanzas(lines):
        if blocks and size(stanza) < SHORT and size(blocks[-1]) + size(stanza) <= FULL:
            blocks[-1] = blocks[-1] + stanza
            continue
        rest = stanza
        while size(rest) > LONG:
            ends = [i for i in range(3, len(rest) - 2) if re.search(r"[.!?;:]['\"]?$", rest[i - 1][1])] or [PIECE // 14]
            full = [i for i in ends if re.search(r"[.!?]['\"]?$", rest[i - 1][1]) and 60 <= size(rest[:i]) <= 145]
            cut = min(full or ends, key=lambda i: abs(size(rest[:i]) - PIECE))
            blocks.append(rest[:cut])
            rest = rest[cut:]
        blocks.append(rest)
    return [(block[0][0], block[-1][0], clean(" ".join(line for _, line in block))) for block in blocks]


def column(block):
    """Where the second column of a table starts, or None for a block that is no table."""
    for cut in range(33, 42):
        wide = [one for one in block if len(one) > cut]
        if wide and len(wide) * 3 > len(block) and all(one[cut] != " " and one[cut - 1] in " ." for one in wide):
            return cut


def prose(lines):
    """Weston's own pages: [heading, ""] or ["", text] for each block. Her two-column tables
    are read across: "first || second"; the family tree keeps its rows."""
    found, block = [], []
    for line in lines + [""]:
        if line:
            block.append(line)
            continue
        whole = clean(" ".join(block))
        cut = column(block) if re.match(r"  \S", block[0] if block else "") else None
        if cut:
            found.append(["", " || ".join(clean(" ".join(one[i:j] for one in block)) for i, j in ((0, cut), (cut, None)))])
        elif block and re.match(r"  [A-Z]", block[0]) and any(one.startswith("      ") for one in block):
            found.append(["", " / ".join("> " * ((len(one) - len(one.lstrip())) // 2 - 1) + clean(one) for one in block)])
        elif block and not re.search("[a-z]", whole) and len(whole) < 90:
            found.append([whole, ""])
        elif block:
            found.append(["", whole])
        block = []
    return found


books = {}


def parts(data):
    """The parts of both volumes by name: "1" to "16" are the Books' verses, and "Introduction",
    "Appendix A", "Excursus C" or "Notes 9" are Weston's own pages."""
    if books:
        return books
    for source in data["source"]:
        lines = text_lines(source)
        name, start, notes = None, 0, False
        marks = []
        for i, line in enumerate(lines):
            if line == "INTRODUCTION":
                marks.append((i, "Introduction"))
            elif re.fullmatch(r"(APPENDIX|EXCURSUS) [A-D]", line):
                marks.append((i, line.capitalize()[:-1] + line[-1]))
            elif line == "APPENDICES":
                marks.append((i, ""))
            elif line == "NOTES":
                notes = True
                marks.append((i, ""))
            elif re.fullmatch(r"BOOK [IVX]+", line):
                number = ROMAN.index(line.split()[1]) + 1
                marks.append((i, f"Notes {number}" if notes else f"Argument {number}"))
            elif re.fullmatch(r" {20,}BOOK [IVX]+", line):
                marks.append((i, str(ROMAN.index(line.split()[1]) + 1)))
        for (i, name), (end, _) in zip(marks, marks[1:] + [(len(lines), "")]):
            part = lines[i + 1:end]
            if name.isdigit():
                while not part[0]:
                    part.pop(0)
                books[name] = verse(part[1:])           # after the Book's title
            elif name.startswith("Argument"):
                books[name] = clean(" ".join(part)).partition("ARGUMENT ")[2]
            elif name:
                books[name] = prose(part)
    return books


pages = {}


def page(data, tab):
    """A tab's text, numbered through from 1: "5:1-480" is lines 1 to 480 of Book V (they must begin and
    end a paragraph), "Notes 5" or "Excursus A" a part of Weston's own."""
    if tab["id"] in pages:
        return pages[tab["id"]]
    found = pages[tab["id"]] = quiz.Page()
    for name in tab["parts"]:
        number, _, span = name.partition(":")
        text = parts(data)[number]
        first = len(found.paragraphs) + 1
        if number.isdigit():
            low, _, high = span.partition("-")
            low, high = int(low or 1), int(high or text[-1][1])
            chosen = [block for block in text if low <= block[0] and block[1] <= high]
            assert (chosen[0][0], chosen[-1][1]) == (low, high), f"{name}: no paragraph starts or ends there"
            heading = f"Book {ROMAN[int(number) - 1]}, lines {low}-{high}"
            found.headings[first] = [heading, "Weston's argument of the whole Book (not a source for cards): "
                                     + parts(data)[f"Argument {number}"]]
            found.paragraphs += [f"(lines {a}-{b}) {line}" for a, b, line in chosen]
            continue
        found.headings[first] = [f"Weston: {number}"]
        for heading, line in text:
            last = found.paragraphs[-1] if len(found.paragraphs) >= first else ""
            if heading:
                found.headings.setdefault(len(found.paragraphs) + 1, []).append(heading)
            elif last and len(found.paragraphs) + 1 not in found.headings and (
                    len(line.split()) + len(last.split()) <= FULL or len(line.split()) < 12):
                found.paragraphs[-1] += " / " + line
            else:
                found.paragraphs.append(line)
    return found


quiz.page = page


def tabs(data):
    total = [0, 0]
    for tab in data["tabs"]:
        paragraphs = page(data, tab).paragraphs
        words = sum(len(text.split()) for text in paragraphs)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} {', '.join(tab['parts'])[:34]:34} ¶1-{len(paragraphs)}, {words} words, {rows} cards")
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
