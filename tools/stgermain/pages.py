"""What the two readers here share: a text of archive.org fetched once into a cache/, and its
lines made into paragraphs. Both texts are later re-typings that mark the pages of the
printed book ("p. 12") and leave a gap at each of their own pages' ends."""
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
AGENT = {"User-Agent": "quiz-tools"}

# The number of a page of the printed book, or of two ("p. 26 p. 27"), and what the machine makes of it.
MARK = re.compile(r"(?:[Pp]\s?[.-]\s?(?:\d{1,3}|[vi]+|S)?\s*)+")
CONTINUES = "[paragraph continues]"
ENDED = re.compile(r"[.!?:;)\"'”’\]*—-](?:\s[\di]{1,2})?$")
SIGNED = re.compile(r"[A-Z][A-Z.’' ]+[.,]?")
ITEM = re.compile(r"(?:\d{1,2}|[ivx]{1,4})\s?\. ")
SHORT = 60      # characters: a shorter block (a date, a letter's address, a signature) joins its neighbor


def lines(folder, item):
    """The lines of an archive.org text ("item/file.txt")."""
    path = HERE / folder / "cache" / (item.partition("/")[0] + ".txt")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request("https://archive.org/download/" + urllib.parse.quote(item), headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    return [re.sub(r"\s+", " ", line).strip() for line in path.read_text("utf-8").split("\n")]


def place(found, line, after=0):
    """Where a line stands: "SECTION I." is the first such line, "SECTION I.#2" the second."""
    text, _, number = line.partition("#")
    return [i for i, one in enumerate(found) if i >= after and one == text][int(number or 1) - 1]


def blocks(found):
    """What stands between blank lines, a list of lines each; None where a page of the book ends."""
    block = []
    for line in [*found, ""]:
        if line and not MARK.fullmatch(line):
            block.append(line)
            continue
        if block:
            yield block
            block = []
        if line:
            yield None


def join(parts):
    """Lines as one text: a word broken at a line's end is joined ("Haupt-" "Staats" keeps its hyphen)."""
    text = parts[0]
    for line in parts[1:]:
        if re.search(r"[A-Za-z]-$", text):
            text = text[:-1] + line if line[:1].islower() else text + line
        else:
            text += " " + line
    return text


def corrected(text, misread):
    """A text with what the machine misread put right: a space beside a hyphen, an apostrophe or a
    comma, and book.json's "misread", whole words or phrases."""
    text = re.sub(r"(?<=[A-Za-z.]) -(?=[A-Za-z])|(?<=[a-z])- (?=[a-z])", "-", text)
    text = text.replace("~", "")
    text = re.sub(r" (?=[,;:]|[’'](?:s|t)\b)", "", text)
    if misread:
        wrong = "|".join(re.escape(one) for one in sorted(misread, key=len, reverse=True))
        text = re.sub(rf"(?<!\w)(?:{wrong})(?!\w)", lambda one: misread[one.group(0)], text)
    return text


def paragraphs(found):
    """The lines' paragraphs. One that a page's end has cut is joined again; a short line (a letter's
    address, a date) opens the paragraph after it, and a signature or a list's item ends the one before."""
    whole, waiting = [], []
    for block in blocks(found):
        if block is None:
            continue
        text = join(block)
        goes_on = text.startswith(CONTINUES)
        text = text.removeprefix(CONTINUES).strip() if hasattr(str, "removeprefix") else text
        if whole and not waiting and (goes_on or text[0].islower() or not ENDED.search(whole[-1])):
            whole[-1] = join([whole[-1], text])
        elif whole and not waiting and len(text) <= SHORT and (SIGNED.fullmatch(text) or ITEM.match(text)):
            whole[-1] += " / " + text
        elif len(text) <= SHORT:
            waiting.append(text)
        else:
            whole.append(" / ".join([*waiting, text]))
            waiting = []
    if waiting:
        whole[-1:] = [" / ".join([*whole[-1:], *waiting])]
    return whole


def plain(text):
    """Text without its accents, as cards spell its words so that they can be typed."""
    text = text.replace("æ", "ae").replace("œ", "oe").replace("Æ", "Ae").replace("Œ", "Oe")
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def run(name, page, doc):
    """The commands of tools/steiner/quiz.py for one book, whose text `page(data, tab)` gives."""
    checking = quiz.check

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

    quiz.page, quiz.check = page, check
    if len(sys.argv) < 2:
        sys.exit(doc)
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "tabs":
        tabs(quiz.book(name), page)
    elif command == "build":
        quiz.build(quiz.book(name))
    else:
        quiz.main(command, name, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")


def tabs(data, page):
    total = [0, 0]
    for tab in data["tabs"]:
        found = page(data, tab).paragraphs
        numbers = quiz.covered(data, tab)
        words = sum(len(found[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} of {len(found)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")
