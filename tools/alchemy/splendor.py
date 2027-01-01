"""Quizzes on Splendor Solis, the alchemical treatises of Solomon Trismosin, in the English
edition explained by J. K. (London, 1920). The commands of tools/steiner/quiz.py, for this book;
the folder splendor holds its book.json, which names the workbook, the source, the text's
sections and the tabs. A card's "paragraphs" are numbered from 1 in each tab.

  splendor.py tabs                    the tabs, with paragraphs, words and cards
  splendor.py outline <tab>           a tab's paragraphs: number, words, first words
  splendor.py read    <tab> [from[-to]]   their text
  splendor.py check   [tab]           format, overlaps, and answers against their paragraphs
  splendor.py review  <tab> [from]    each paragraph with its cards, and which have none
  splendor.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is archive.org's reading of Cornell's copy, fetched once into splendor/cache/
(git-ignored). `build` needs only the cards. The pictures are splendor_pictures.py's."""
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
AGENT = {"User-Agent": "quiz-tools"}

# A page's number, a sheet's letter, a speck; and the captions of the plates.
PAGE = re.compile(r"\W*(?:[\dIlie]{1,3}|[a-zA-Z]|7\^|J\.K\.|es)\W*")
PLATE = re.compile(r".{0,3}LATE .*—.*|Plate .*—.*|\W*.{0,2}a.{1,3}\s\W{0,2}(?:f|p|fl|pi|pl)\. ?\S{1,5}\s?\S{0,4}\W*\d?\W*|\[ferf f\. 38\.\]")


def lines(data):
    """The book's lines between those book.json names "first" and "last", "" for a blank one."""
    source = data["source"]
    path = data["dir"] / "cache" / source.rpartition("/")[2]
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    found = [re.sub(r"\s+", " ", line).strip() for line in path.read_text("utf-8").split("\n")]
    first = found.index(data["first"])
    return found[first:found.index(data["last"], first)]


def mended(data, text):
    """A paragraph with what the scan's reading has wrong put right ("mend" in book.json)."""
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    for wrong, right in data["mend"].items():
        text = text.replace(wrong, right)
    return text


def joined(before, after):
    """A paragraph and its next line; a word broken at the line's end is made whole."""
    return before[:-1] + after if re.search(r"[a-z]-$", before) and after[:1].islower() else f"{before} {after}"


def sections(data):
    """The text's sections, title: paragraphs. A section starts at the line book.json gives (its
    nth such line), which is left out where it is a heading; every other line in capitals is a
    page's head and dropped, as are page numbers and the plates' captions."""
    starts, seen = {(line, nth): title for title, line, nth in data["sections"]}, {}
    found, now, blank = {}, None, True
    for line in lines(data):
        seen[line] = seen.get(line, 0) + 1
        if (line, seen[line]) in starts:
            now = found.setdefault(starts[line, seen[line]], [])
            blank = True
            if line != line.upper():
                now.append(line)
                blank = False
        elif not line or PAGE.fullmatch(line) or PLATE.fullmatch(line):
            blank = True
        elif not re.search("[a-z]{2}", line) and re.search("[A-Z]{2}", line) and line not in data["keep"]:
            blank = True
        elif now and now[-1:] and (not blank or line[0].islower() or not re.search(r"[.!?:][\"'’)]*\s*$", now[-1])):
            now[-1] = joined(now[-1], line)
            blank = False
        else:
            now.append(line)
            blank = False
    assert len(found) == len(data["sections"]), sorted(set(starts.values()) - set(found))
    return {title: divided(data, [mended(data, text) for text in texts]) for title, texts in found.items()}


def divided(data, texts):
    """The paragraphs, the very long ones cut before the words book.json lists as "divide"."""
    found = []
    for text in texts:
        cuts = sorted(text.index(words) for words in data.get("divide", []) if words in text)
        found += [text[a:b].strip() for a, b in zip([0] + cuts, cuts + [len(text)]) if text[a:b].strip()]
    return found


books, pages = {}, {}


def page(data, tab):
    """A tab's text: the sections it names, their paragraphs numbered through."""
    if data["dir"] not in books:
        books[data["dir"]] = sections(data)
    if tab["id"] not in pages:
        found = pages[tab["id"]] = quiz.Page()
        for title in tab["sections"]:
            found.headings.setdefault(len(found.paragraphs) + 1, []).append(title)
            found.paragraphs += books[data["dir"]][title]
    return pages[tab["id"]]


quiz.page = page


def tabs(data):
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        words = sum(len(page(data, tab).paragraphs[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


def main(name, arguments, usage):
    if not arguments:
        sys.exit(usage)
    command, rest = arguments[0], arguments[1:]
    if command == "tabs":
        tabs(quiz.book(name))
    elif command == "build":
        quiz.build(quiz.book(name))
    else:
        quiz.main(command, name, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")


if __name__ == "__main__":
    main("splendor", sys.argv[1:], __doc__)
