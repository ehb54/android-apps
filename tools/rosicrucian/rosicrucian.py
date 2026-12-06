"""Quizzes on the three Rosicrucian texts: the Fama Fraternitatis (1614), the Confessio
Fraternitatis (1615) and the Chymical Wedding of Christian Rosenkreutz (1616). The commands
of tools/steiner/quiz.py, for these texts; each is a folder (fama) whose book.json names its
workbook, its source and its tabs; a card's "paragraphs" are the text's paragraphs, numbered
from 1 for each source page (the Fama, the Confessio, a day of the Chymical Wedding).

  rosicrucian.py tabs    <text>                 the tabs, with paragraphs, words and cards
  rosicrucian.py outline <text> <tab>           a tab's paragraphs: number, words, first words
  rosicrucian.py read    <text> <tab> [from[-to]]   their text
  rosicrucian.py check   <text> [tab]           format, overlaps, and answers against their paragraphs
  rosicrucian.py review  <text> <tab> [from]    each paragraph with its cards, and which have none
  rosicrucian.py build   [text ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)

The sources are in the public domain and are fetched once into cache/ (git-ignored):
Wikisource's transcription of Thomas Vaughan's translation of the Fama and the Confessio
(1652), and Benjamin Rowe's edition (2000, in today's spelling) of Ezechiel Foxcroft's
translation of the Chymical Wedding (1690), as archive.org's text of it."""
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"
AGENT = {"User-Agent": "android-apps quiz tools (https://github.com/ehb54/android-apps)"}


def cached(name, url):
    """A source's bytes, fetched once into cache/."""
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        request = urllib.request.Request(url, headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
    return path.read_text("utf-8")


# --- Wikisource: the Fama and the Confessio ------------------------------------------------

class Wikisource(HTMLParser):
    """A Wikisource page's paragraphs and list items, leaving out its header, notes, page
    numbers and footnote marks. Drop initials and the long s are spans inside a word, so text
    is joined as it comes."""

    SKIP = ("wst-header", "licenseContainer", "ws-noexport", "pagenum", "reference", "mw-editsection")

    def __init__(self):
        super().__init__()
        self.stack = []         # for each open element: whether it is skipped
        self.text = None
        self.paragraphs = []

    def skipping(self):
        return any(self.stack)

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "img", "hr", "wbr", "meta", "link", "input"):
            if tag == "br" and self.text is not None:
                self.text += " "
            alt = dict(attrs).get("alt") or ""
            if tag == "img" and re.fullmatch("[A-Z]", alt) and self.text is not None and not self.skipping():
                self.text += alt        # a drop initial drawn as a picture
            return
        classes = (dict(attrs).get("class") or "") + " " + (dict(attrs).get("id") or "")
        if "wst-gap" in classes and self.text is not None:
            self.text += " "            # a gap between two names on one line
        skip = tag in ("style", "script", "sup") or any(name in classes for name in self.SKIP)
        self.stack.append(skip)
        if tag in ("p", "li") and not self.skipping():
            self.flush()
            self.text = ""

    def handle_endtag(self, tag):
        if tag in ("br", "img", "hr", "wbr", "meta", "link", "input"):
            return
        if self.stack:
            self.stack.pop()
        if tag in ("p", "li"):
            self.flush()

    def handle_data(self, data):
        if self.text is not None and not self.skipping():
            self.text += data

    def flush(self):
        if self.text is not None:
            text = re.sub(r"\s+", " ", self.text.replace("\u200b", "").replace("ſ", "s")).strip()
            if len(text) > 60 or (text and not self.paragraphs):
                self.paragraphs.append(text)
            elif text:
                self.paragraphs[-1] += " / " + text     # a line of verse or a short line
        self.text = None


def wikisource(title):
    """A Wikisource page as paragraphs; a short one (a line of verse, a list item) joins the one
    before it."""
    name = re.sub(r"\W+", "-", title).strip("-") + ".json"
    url = ("https://en.wikisource.org/w/api.php?action=parse&format=json&formatversion=2&prop=text&page="
           + urllib.parse.quote(title.replace(" ", "_")))
    parser = Wikisource()
    parser.feed(json.loads(cached(name, url))["parse"]["text"])
    parser.close()
    parser.flush()
    return parser.paragraphs


# --- archive.org: the Chymical Wedding ------------------------------------------------------

# The first letter of each day is a drop capital, which the text of the scan leaves out.
DROPPED = {     # how a day begins in the scan, and what it lost there
    "n an evening": "O", "had hardly got": "I ", "ow as soon": "N", "was still lying": "I ",
    "he night was": "T", "ext morning": "N", "fter eight": "A",
}
# A page's number, which the scan reads now and then as letters ("Page  io", "Page  7 6").
PAGE = re.compile(r"Page\s+[\dilno ]{1,5}")


def archive(item, start, until):
    """The paragraphs of an archive.org text from the line that reads `start` up to the one
    that reads `until` (or the end): "Page N" lines dropped, a paragraph split by a page joined
    again, words broken at a line's end mended, lines of verse joined into one paragraph."""
    raw = cached(re.sub(r"\W+", "-", item).strip("-") + ".txt", "https://archive.org/download/" + urllib.parse.quote(item))
    lines = [line.strip() for line in raw.replace("\r\n", "\n").split("\n")]
    first = lines.index(start) + 1
    end = lines.index(until, first) if until else len(lines)
    words = Counter(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", raw))
    blocks, block = [], []
    for line in lines[first:end] + [""]:
        if PAGE.fullmatch(line):
            blocks.append(None)         # a page break
        elif line:
            block.append(line)
            continue
        if block:
            blocks.append(mend(block, words))
            block = []
    paragraphs = []
    broken = False                      # the last paragraph went on over a page break
    for text in blocks:
        if text is None:
            broken = bool(paragraphs) and not re.search(r"[.!?:;)\"'”’]$", paragraphs[-1])
            continue
        text = re.sub(r"\s+", " ", text).strip()
        for start, lost in DROPPED.items():
            if not paragraphs and text.startswith(start):
                text = lost + text
        if paragraphs and (broken or text[0].islower()):
            paragraphs[-1] += " " + text
        elif paragraphs and len(text) <= 60:
            paragraphs[-1] += " / " + text      # a line of verse or a short line
        else:
            paragraphs.append(text)
        broken = False
    return paragraphs


def mend(lines, words):
    """A paragraph's lines as one text. A word broken at a line's end ("affec-" "tion") is
    joined, keeping the hyphen where the text writes the word with one elsewhere."""
    text = lines[0]
    for line in lines[1:]:
        found = re.search(r"([A-Za-z]+)-$", text)
        after = re.match(r"[A-Za-z]+", line)
        if found and after and not text.endswith(" -"):
            joined = (found.group(1) + after.group(0)).lower()
            hyphened = f"{found.group(1)}-{after.group(0)}".lower()
            if words[hyphened] > 0 and words[joined] == 0:
                text += line
            else:
                text = text[:-1] + line
        else:
            text += " " + line
    return text


# --- quiz.py, on these sources --------------------------------------------------------------

def paragraphs_of(source):
    if "wikisource" in source:
        found = wikisource(source["wikisource"])
    else:
        found = archive(source["archive"], source["start"], source.get("until"))
    return found[source.get("from", 1) - 1:source.get("to", len(found))]


def page(data, tab):
    """A tab's text: its source page, numbered from 1 (a tab's "from" and "to" take a part).
    A source may be "parts", each a source with its own "from" and "to", numbered through."""
    whole = quiz.Page()
    source = {**data.get("source", {}), **tab.get("source", {})}
    for part in source.get("parts", [source]):
        if "heading" in part:
            whole.headings.setdefault(len(whole.paragraphs) + 1, []).append(part["heading"])
        whole.paragraphs += paragraphs_of(part)
    return whole


quiz.page = page


def tabs(name):
    data = quiz.book(name)
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        paragraphs = page(data, tab).paragraphs
        words = sum(len(paragraphs[n - 1].split()) for n in numbers)
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} {words} words, {len(quiz.cards(data, tab))} cards")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])
