"""Quizzes in English on medieval Latin texts: Alan of Lille's Anticlaudianus (about 1182).
The commands of tools/steiner/quiz.py, for these texts; each is a folder (anticlaudianus)
whose book.json names its workbook, its source and its tabs. A card's "paragraphs" are the
source's sections, numbered through the tab from 1, each headed by its part of the poem and
its lines ("Book 1, lines 18-32").

  medieval.py tabs    <text>                 the tabs, with sections, words and cards
  medieval.py outline <text> <tab>           a tab's sections: number, words, first words
  medieval.py read    <text> <tab> [from[-to]]   their text
  medieval.py check   <text> [tab]           format, overlaps, lengths
  medieval.py review  <text> <tab> [from]    each section with its cards, and which have none
  medieval.py build   [text ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)

The Latin text is in the public domain and is fetched once into cache/ (git-ignored):
IntraText's edition of the Anticlaudianus (LAT0842), a page per section of the poem, read
in the order of its table of contents."""
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"
AGENT = {"User-Agent": "android-apps quiz tools (https://github.com/ehb54/android-apps)"}
INTRATEXT = "https://www.intratext.com/IXT/"

# IntraText's headings, and the names cards and `read` give the parts of the poem.
PARTS = {
    "Prologus": "Prose prologue", "PROLOGUS": "Verse prologue",
    "LIBER PRIMUS": "Book 1", "LIBER SECUNDUS": "Book 2", "LIBER TERTIUS": "Book 3",
    "LIBER QUARTUS": "Book 4", "LIBER QUINTUS": "Book 5", "LIBER SEXTUS": "Book 6",
    "LIBER SEPTIMUS": "Book 7", "LIBER OCTAVUS": "Book 8", "LIBER NONUS ET VLTIMUS": "Book 9",
}


def cached(name, url):
    """A page's text, fetched once into cache/ (IntraText's pages are ISO-8859-1)."""
    path = CACHE / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        time.sleep(0.3)
        request = urllib.request.Request(url, headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
    return path.read_bytes().decode("latin-1")


class Blocks(HTMLParser):
    """A page's paragraphs, each a list of lines (a <br> ends a line), after the link that
    hides the concordance and before the closing navigation."""

    def __init__(self):
        super().__init__()
        self.started = False
        self.done = False
        self.blocks = []
        self.lines = None

    def handle_starttag(self, tag, attrs):
        if self.done:
            return
        if tag == "p" and self.started:
            self.close_block()
            self.lines = [""]
        elif tag == "br" and self.lines is not None:
            self.lines.append("")

    def handle_endtag(self, tag):
        if tag == "p":
            self.close_block()

    def handle_data(self, data):
        if "hide the links to concordance" in data:
            self.started = True
        elif self.started and re.match(r"\s*Previous\s*-\s*Next", data):
            self.close_block()
            self.done = True
        elif self.lines is not None and not self.done:
            self.lines[-1] += data

    def close_block(self):
        if self.lines is not None:
            lines = [re.sub(r"\s+", " ", line).strip() for line in self.lines]
            if any(lines):
                self.blocks.append([line for line in lines if line])
        self.lines = None


def sections(work):
    """The work's sections in order, as (part, lines, text): the part of the poem ("Book 1"),
    its lines ("18-32", or "" for the prose prologue), and its text, lines of verse joined by " / "."""
    index = cached(f"{work}/index.htm", f"{INTRATEXT}{work}/")
    pages = list(dict.fromkeys(re.findall(r'href="?(_P[0-9A-Z]+\.HTM)', index, re.I)))
    found, part = [], None
    for name in pages:
        parser = Blocks()
        parser.feed(cached(f"{work}/{name}", f"{INTRATEXT}{work}/{name}"))
        parser.close()
        lines, text, mine = "", [], None
        for block in parser.blocks:
            joined = " ".join(block)
            if joined in PARTS:
                part = PARTS[joined]        # a heading at a page's end names the next page's part
            elif re.fullmatch(r"\[\d+-\d+\]", joined):
                lines = joined[1:-1]
            else:
                mine = mine or part
                text += block
        if text:
            found.append((mine, lines, " / ".join(text)))
    return found


def page(data, tab):
    """A tab's text: the sections of its parts of the poem, numbered through from 1, each
    headed by its part and lines."""
    whole = quiz.Page()
    for part, lines, text in sections(data["source"]["intratext"]):
        if part in tab["parts"]:
            whole.paragraphs.append(text)
            whole.headings[len(whole.paragraphs)] = [f"{part}, lines {lines}" if lines else part]
    return whole


quiz.page = page


def tabs(name):
    data = quiz.book(name)
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        paragraphs = page(data, tab).paragraphs
        words = sum(len(paragraphs[n - 1].replace(" / ", " ").split()) for n in numbers)
        print(f"{tab['id']:4} {tab['name']:31} §{numbers[0]}-{numbers[-1]} {words} words, {len(quiz.cards(data, tab))} cards")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])
