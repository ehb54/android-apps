"""Quizzes on The Hermetic Museum, Restored and Enlarged (London, 1893), A. E. Waite's edition in
English of the Musaeum Hermeticum of 1678, twenty-two alchemical tracts in two volumes. The commands
of tools/steiner/quiz.py, for this book; the folder museum holds its book.json, which names the
workbook, the sources, the tracts ("texts") and the tabs, and misread.json, the words the scan
misreads. A card's "paragraphs" are numbered from 1
in each tract, or through the tracts a tab names.

  museum.py tabs                    the tabs, with paragraphs, words and cards
  museum.py outline <tab>           a tab's paragraphs: number, words, first words
  museum.py read    <tab> [from[-to]]   their text
  museum.py check   [tab]           format, overlaps, and answers against their paragraphs
  museum.py review  <tab> [from]    each paragraph with its cards, and which have none
  museum.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)
  museum.py texts                   the tracts, with paragraphs and words
  museum.py whole   <tract> [from[-to]]   a tract's text, whatever the tabs take of it

The text is archive.org's reading of a scan of the 1893 edition, and for what that scan lacks a copy of
the same text from the web, fetched once into museum/cache/ (git-ignored). `build` needs only the cards."""
import json
import re
import sys
import unicodedata
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "museum"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}

# The titles over the pages; the scan reads them with a letter or two wrong, and their numbers badly.
HEADS = [
    "THE HERMETIC MUSEUM", "PREFACE TO ENGLISH EDITION", "PREFACE TO ORIGINAL EDITION", "THE GOLDEN TRACT",
    "THE GOLDEN AGE RESTORED", "THE SOPHIC HYDROLITH", "A DEMONSTRATION OF NATURE", "A PHILOSOPHICAL SUMMARY",
    "THE ONLY TRUE WAY", "THE GLORY OF THE WORLD", "A TRACT OF GREAT PRICE", "THE BOOK OF ALZE",
    "THE BOOK OF LAMBSPRING", "THE GOLDEN TRIPOD", "THE ORDINAL OF ALCHEMY", "THE TESTAMENT OF CREMER",
    "THE NEW CHEMICAL LIGHT", "AN OPEN ENTRANCE", "THE SECRETS OF ALCHEMY", "TREATISES OF PHILALETHES",
    "HELVETIUS GOLDEN CALF", "THE ALL WISE DOORKEEPER",
]
# The web copy's page breaks: its title, blank lines and its address.
WEB = re.compile(r"\n[^\n]*\n\n+http://www\.fratermd[^\n]*\n")
# The printer's marks at a sheet's foot ("VOL. II. M"), and lone numbers and specks.
SIGNATURE = re.compile(r"(?:V[Oo][LlIiUuNn][,.]? ?[I1LlH]{1,2}[.,]?,? ?)?[A-Z][A-Za-z]?\d?|\W+|[\dIlO]{1,3}")
MARK = re.compile(r"\bV[Oo][LlUuNnRr][,.]? ?[I1LlH]{1,2}[.,],? ?[A-Z][A-Za-z]?\b[.,]? ?")
END = re.compile(r"[.!?:;][\"'”’)\]]*$")


def lines(source):
    """A text's lines, single-spaced."""
    path = CACHE / source.rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    text = "\n".join(re.sub(r"\s+", " ", line).strip() for line in path.read_text("utf-8").split("\n"))
    return WEB.sub("\n\f\n", text).split("\n")


def capitals(text):
    big, small = len(re.findall("[A-Z]", text)), len(re.findall("[a-z]", text))
    return big > 2 and small <= big * 0.25


def page_head(line):
    """Whether a line that stands alone is a page's title with its number."""
    if not capitals(line):
        return False
    bare = re.sub(r"\s+", " ", re.sub(r"[^A-Za-z]+", " ", line)).strip()
    bare = re.sub(r"^(?:[a-zIlOSG]{1,3} )+|(?: [a-zIlOSG]{1,3})+$", "", bare)
    return any(abs(len(bare) - len(head)) < 5 and SequenceMatcher(None, bare, head).ratio() > 0.86 for head in HEADS)


def place(found, name):
    text, _, number = name.partition("#")
    where = [i for i, line in enumerate(found) if line == text]
    assert len(where) >= int(number or 1), f"no line {name!r}"
    return where[int(number or 1) - 1]


def blocks(found):
    """What stands between blank lines, a list of lines each; an empty list for a page break."""
    block = []
    for line in found + [""]:
        if line:
            block.append(line)
            continue
        if block:
            yield [] if block == ["\f"] or len(block) == 1 and page_head(block[0]) else block
        block = []


def joined(text, more):
    """Two lines, or two parts of a paragraph, as one; a word broken at the end of the first is mended."""
    if re.search(r"[A-Za-z]-$", text) and re.match(r"[a-z]", more):
        return text[:-1] + more
    return f"{text} {more}"


def verses(found):
    """A tract in verse: a paragraph for each of its figures ("Figure I", the words over and under the
    picture, the verses), its lines marked " / "."""
    paragraphs = []
    for block in filter(None, blocks(found)):
        text = " / ".join(block)
        if not paragraphs or re.match(r"Figure [IVX]+$", block[0]):
            paragraphs.append(text)
        else:
            paragraphs[-1] += " / " + text
    return paragraphs


def stretch(data, part):
    """One stretch of a source as paragraphs. `after` and `until` are the lines it stands between
    ("CHAPTER II.#2" is the second such line). A heading stands in brackets before its paragraph."""
    whole = lines(data["sources"][part["source"]])
    whole = whole[place(whole, part["after"]) + 1:place(whole, part["until"])]
    if part.get("verse"):
        return verses(whole)
    paragraphs, headings, broken, chapter = [], [], False, False
    for block in blocks(whole):
        if block and page_head(block[0]):
            block = block[1:]
            broken = bool(paragraphs)
        if not block:
            broken = bool(paragraphs)
            continue
        if len(block) > 1 and SIGNATURE.fullmatch(block[-1]):
            block = block[:-1]
        text = block[0]
        for line in block[1:]:
            text = joined(text, line)
        if SIGNATURE.fullmatch(text):
            continue
        title = chapter and len(block) < 4 and len(text.split()) < 25 and bool(END.search(text))
        opens = bool(re.match(r"\W*CHAPTER ", text)) and len(block) < 5
        if capitals(text) or title or opens:
            headings.append(text)
            chapter = not title and (opens or bool(re.search(r"(?:TREATISE|TRACT|KEY)\W*$", text)))
            broken = False
            continue
        text = re.sub(r"^[.,;:'‘’*_~|«»=\-—°\s]+(?=[A-Za-z(\[“])", "", text)
        text = re.sub(r"(?<=[.!?:;\"”’])\s+[^\w\s\"”’)\]]+$|\s+[~|*_°]+$", "", text)
        open_end = paragraphs and not END.search(paragraphs[-1]) and (broken or len(paragraphs[-1].split()) > 14)
        if paragraphs and not headings and (open_end or re.match(r"[a-z]", text)):
            paragraphs[-1] = joined(paragraphs[-1], text)
        else:
            paragraphs.append((f"[{' '.join(headings)}] " if headings else "") + text)
        headings, broken, chapter = [], False, False
    return paragraphs


SHORT = 25      # words: a shorter paragraph goes with the next one ("short" in a tract sets another)
texts = {}


def tract(data, name):
    """A tract's paragraphs, its stretches one after another, with what the scan misreads put right."""
    if name not in texts:
        found = []
        for part in data["texts"][name]["parts"]:
            more = stretch(data, part)
            if part.get("joins"):
                found[-1] = joined(found[-1], more.pop(0))
            found += more
        text = re.sub(r"[_|~«»<>\\]+", "", MARK.sub("", "\n".join(found))).replace("  ", " ")
        misread = json.loads((data["dir"] / "misread.json").read_text())
        text = re.sub(r"[^\W\d_]+", lambda m: misread.get(m.group(0), m.group(0)), text)
        for wrong, right in data["texts"][name].get("mend", []):
            assert wrong in text, f"{name} has no {wrong!r}"
            text = text.replace(wrong, right)
        if "split" in data["texts"][name]:      # sayings printed without a line between them
            text = re.sub(data["texts"][name]["split"], "\n", text)
        short = data["texts"][name].get("short", SHORT)
        whole = texts[name] = []
        for paragraph in text.split("\n"):
            if whole and len(whole[-1].split()) < short and not re.match(r"\[(?:CHAPTER|[A-Z]+ KEY)", paragraph):
                whole[-1] += " " + paragraph
            else:
                whole.append(paragraph)
        if len(whole) > 1 and len(whole[-1].split()) < short:
            last = whole.pop()
            whole[-1] += " " + last
    return texts[name]


def page(data, tab):
    """A tab's text: the tracts it names, their paragraphs numbered through."""
    whole = quiz.Page()
    for name in tab["text"].split():
        whole.headings[len(whole.paragraphs) + 1] = [data["texts"][name]["title"]]
        whole.paragraphs += tract(data, name)
    return whole


quiz.page = page


def plain(text):
    """Text without its accents and ligatures, as cards spell the book's words so that they can be typed."""
    for letter, spelled in {"æ": "ae", "œ": "oe", "Æ": "Ae", "Œ": "Oe"}.items():
        text = text.replace(letter, spelled)
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def check(data, tab):
    """quiz.py's check, against the text without its accents."""
    def plain_page(data, tab):
        found = quiz.Page()
        found.paragraphs = [plain(text) for text in page(data, tab).paragraphs]
        return found
    quiz.page = plain_page
    try:
        return checking(data, tab)
    finally:
        quiz.page = page


checking, quiz.check = quiz.check, check


def tabs(data):
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        words = sum(len(page(data, tab).paragraphs[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "tabs":
        tabs(quiz.book(BOOK))
    elif command == "texts":
        book = quiz.book(BOOK)
        for name, text in book["texts"].items():
            found = tract(book, name)
            print(f"{name:12} {len(found):4} paragraphs {sum(len(p.split()) for p in found):6} words  {text['title']}")
    elif command == "whole":
        book = quiz.book(BOOK)
        book["tabs"] = [{"id": rest[0], "name": rest[0], "text": rest[0]}]
        quiz.read(book, book["tabs"][0], rest[1] if len(rest) > 1 else None)
    elif command == "build":
        quiz.build(quiz.book(BOOK))
    else:
        quiz.main(command, BOOK, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")
