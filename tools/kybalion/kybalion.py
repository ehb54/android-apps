"""Quizzes on The Kybalion by "Three Initiates" (Chicago, 1908). The commands of
tools/steiner/quiz.py, for this book; its folder (kybalion) has a book.json that names the
workbook, the source and the tabs; a card's "paragraphs" are the text's paragraphs, numbered
from 1 in each tab.

  kybalion.py tabs    <book>                 the tabs, with paragraphs, words and cards
  kybalion.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  kybalion.py read    <book> <tab> [from[-to]]   their text
  kybalion.py check   <book> [tab]           format, overlaps, and answers against their paragraphs
  kybalion.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  kybalion.py build   [book ...]             the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's, fetched once into cache/ (git-ignored). tools/besant uses
this reader too."""
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
AGENT = {"User-Agent": "quiz-tools"}
SHORT = 60          # a block of at most so many characters joins the paragraph before it, if no heading stands between


def cached(number):
    """A Project Gutenberg ebook's plain text, fetched once into the book's own cache/."""
    path = quiz.HERE / "cache" / f"pg{number}.txt"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        request = urllib.request.Request(f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt", headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    return path.read_text("utf-8-sig").replace("\r\n", "\n")


def plain(text):
    """A block as one line, without the underscores that stand for italics."""
    return " ".join(re.sub(r"_([^_]+)_", r"\1", " ".join(text.split())).split())


def sections(data):
    """The book's sections by their first line ("CHAPTER IV."): each a list of blocks of text,
    with its headings (the lines in capitals, and those that data["heading"] matches) marked."""
    text = cached(data["source"])
    start = re.search(r"^\*\*\* START OF .*$", text, re.M).end()
    end = re.search(rf"^(?:{data['end']})", text, re.M).start()
    found, current = {}, None
    for block in re.split(r"\n[ \t]*\n", text[start:end]):
        line = plain(block)
        if re.fullmatch(data["section"], line):
            current = found[line] = []          # the contents name each chapter too: the last one stands
        elif line and current is not None:
            letters = re.sub(r"\([a-z]\)|\(.*?ed\)|[^A-Za-z]", "", line)
            heading = len(line) <= 80 and letters.isupper() or re.fullmatch(data.get("heading", r"(?!)"), line)
            current.append((bool(heading), line))
    return found


def notes(data):
    """The book's footnotes by number, if it has any."""
    text = cached(data["source"])
    _, _, after = text.partition("\nFOOTNOTES:\n")
    after = re.split(r"\n\*\*\* END OF|\n[ \t]+\*[ \t]+\*", after)[0]
    return {number: plain(note) for number, note in re.findall(r"^\[(\d+)\] (.*?)(?=^\[\d+\] |\Z)", after, re.M | re.S)}


pages = {}


def page(data, tab):
    """A tab's text: its sections, numbered through from 1 (a tab's "from" and "to" take a part).
    A footnote stands at the end of the paragraph that has its mark."""
    key = (data["source"], *tab["sections"])
    if key in pages:
        return pages[key]
    whole = quiz.Page()
    paragraphs = whole.paragraphs
    book, footnotes = sections(data), notes(data)
    for name in tab["sections"]:
        whole.headings.setdefault(len(paragraphs) + 1, []).append(name)
        for heading, text in book[name]:
            if heading:
                whole.headings.setdefault(len(paragraphs) + 1, []).append(text)
            elif len(text) <= SHORT and paragraphs and len(paragraphs) + 1 not in whole.headings:
                paragraphs[-1] += " / " + text
            else:
                paragraphs.append(text)
    for n, text in enumerate(paragraphs):
        paragraphs[n] += "".join(f" [Note {mark}: {footnotes[mark]}]" for mark in re.findall(r"\[(\d+)\]", text))
    pages[key] = whole
    return whole


quiz.page = page


def tabs(name):
    data = quiz.book(name)
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        paragraphs = page(data, tab).paragraphs
        words = sum(len(re.sub(r"\[Note .*", "", paragraphs[n - 1]).split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} of {len(paragraphs)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


def main(doc):
    if len(sys.argv) < 2:
        sys.exit(doc)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])


if __name__ == "__main__":
    main(__doc__)
