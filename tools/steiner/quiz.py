"""Quizzes on Rudolf Steiner's books and lectures, with the standard library only.
Each book is a folder here (ga004): book.json names its workbook, its page on
the Rudolf Steiner Archive and its tabs; NN.tsv holds a tab's questions: one line
each of question, answer, and the paragraph(s) of the page the answer comes from.

  quiz.py tabs    <book>             the tabs, with pages, paragraphs, words and cards
  quiz.py outline <book> <tab>       the paragraphs a tab covers: number, words, first words
  quiz.py read    <book> <tab> [from[-to]]   their text (about 3000 words a time), from the archive
  quiz.py check   <book> [tab]       format, overlaps, copied wording, and answers against their paragraphs
  quiz.py review  <book> <tab> [from]    each paragraph with its cards, and which paragraphs have none
  quiz.py build   [book ...]         the workbooks, in apps/quiz/samples (then regenerate the catalog)
  quiz.py find    <pattern> <GA113 ...>  the volumes' English pages and paragraphs that match, for a topic

Pages are read into memory and never saved: the translations are not ours to copy."""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
SAMPLES = HERE.parent.parent / "apps/quiz/samples"
CHUNK = 3000        # words `read` prints at a time (more would not show inline)
COPIED = 7          # words in a row shared with the text that `check` points out
LONGEST_TAB = 31    # characters in a tab's name, Excel's limit


def book(name):
    data = json.loads((HERE / name / "book.json").read_text())
    data["dir"] = HERE / name
    for tab in data["tabs"]:
        assert len(tab["name"]) <= LONGEST_TAB, f"tab name too long: {tab['name']}"
    return data


def find(data, tab):
    return next(t for t in data["tabs"] if t["id"] == tab)


def cards(data, tab):
    path = data["dir"] / f"{tab['id']}.tsv"
    if not path.exists():
        return []
    return [line.split("\t") for line in path.read_text().splitlines() if line and not line.startswith("#")]


class Page(HTMLParser):
    """A page's paragraphs (those over 60 characters, numbered from 1) and the headings before them."""

    def __init__(self):
        super().__init__()
        self.inside = False
        self.skip = 0
        self.heading = False
        self.text = None
        self.paragraphs = []
        self.headings = {}
        self.title = ""
        self.in_title = False

    def flush(self):
        if self.text is not None:
            text = re.sub(r"\s+", " ", self.text).strip()
            if self.heading:
                if text:
                    self.headings.setdefault(len(self.paragraphs) + 1, []).append(text)
            elif len(text) > 60:
                self.paragraphs.append(text)
            elif text and self.paragraphs:      # a short list item or line of verse
                self.paragraphs[-1] += " / " + text
        self.text = None
        self.heading = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
        elif tag == "main":
            self.inside = True
        elif tag in ("script", "style"):
            self.skip += 1
        elif tag in ("p", "li") or re.fullmatch("h[1-6]", tag):
            self.flush()
            self.text = ""
            self.heading = tag[0] == "h"
        elif tag == "br" and self.text is not None:
            self.text += " "

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag in ("script", "style"):
            self.skip -= 1
        elif tag in ("p", "li", "main") or re.fullmatch("h[1-6]", tag):
            self.flush()
        if tag == "main":
            self.inside = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.inside and not self.skip and self.text is not None:
            self.text += data


class Verses(HTMLParser):
    """A chapter of the Bible on eBible.org: its verses are the paragraphs, numbered as in the Bible."""

    def __init__(self):
        super().__init__()
        self.inside = False
        self.number = None
        self.label = False
        self.verses = {}
        self.paragraphs = []
        self.headings = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and attrs.get("class") == "main":
            self.inside = True
        elif tag == "ul" and self.inside:       # the links after the last verse
            self.inside = False
        elif tag == "span" and attrs.get("class") == "verse":
            self.number = int(attrs["id"][1:])
            self.verses[self.number] = ""
            self.label = True

    def handle_endtag(self, tag):
        if tag == "span":
            self.label = False

    def handle_data(self, data):
        if self.inside and self.number and not self.label:
            self.verses[self.number] += data

    def close(self):
        super().close()
        assert sorted(self.verses) == list(range(1, len(self.verses) + 1)), "verses missing"
        self.paragraphs = [re.sub(r"\s+", " ", self.verses[n]).strip() for n in sorted(self.verses)]


pages = {}


def fetch(url):
    # Some addresses have dashes and the like in them ("52_1906–1908.html").
    request = urllib.request.Request(urllib.parse.quote(url, safe=":/%?=&"), headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(4):            # a site that is slow now and then
        time.sleep(0.3 + 5 * attempt)
        try:
            return urllib.request.urlopen(request, timeout=60).read().decode("utf-8", "replace")
        except OSError:
            if attempt == 3:
                raise


def load(url, verses=False):
    """A page's paragraphs, kept in memory for this run only."""
    if url not in pages:
        pages[url] = Verses() if verses else Page()
        pages[url].feed(fetch(url))
        pages[url].close()
    return pages[url]


def title(found):
    return re.sub(r"\s+\W+\s+Rudolf Steiner Archive$", "", " ".join(getattr(found, "title", "").split()))


def page(data, tab):
    """A tab's page; a tab may name several, whose paragraphs are then numbered through.
    "page.html#12-18" (or "#12") takes only those paragraphs of a page, headed by its title,
    and a full address names a page of another volume: a topic gathered from several."""
    whole = Page()
    for name in tab["page"].split():
        address, _, part = name.partition("#")
        found = load(urllib.parse.urljoin(data["base"], address), data.get("verses"))
        first, _, last = part.partition("-")
        first, last = int(first or 1), int(last or first or len(found.paragraphs))
        assert 1 <= first <= last <= len(found.paragraphs), f"{address} has no paragraphs {part}"
        before = len(whole.paragraphs) - first + 1
        whole.paragraphs += found.paragraphs[first - 1:last]
        if part:
            whole.headings.setdefault(before + first, []).append(f"{title(found) or address}, ¶{part} of its page")
        for n, headings in found.headings.items():
            if first <= n <= last:
                whole.headings.setdefault(before + n, []).extend(headings)
    return whole


def covered(data, tab):
    """The paragraph numbers a tab covers: its "from" and "to", or the whole page."""
    last = len(page(data, tab).paragraphs)
    return range(tab.get("from", 1), min(tab.get("to", last), last) + 1)


def outline(data, tab):
    found = page(data, tab)
    for n in covered(data, tab):
        for heading in found.headings.get(n, []):
            print("##", heading)
        text = found.paragraphs[n - 1]
        print(f"[{n}] {len(text.split())} words: {' '.join(text.split()[:12])}")


def read(data, tab, span):
    found = page(data, tab)
    numbers = covered(data, tab)
    first, _, last = (span or str(numbers.start)).partition("-")
    words = 0
    for n in numbers:
        if n < int(first) or (last and n > int(last)):
            continue
        text = found.paragraphs[n - 1]
        if not last and words and words + len(text.split()) > CHUNK:
            print(f"-- more: read again from {n} (the tab ends at {numbers[-1]})")
            return
        words += len(text.split())
        for heading in found.headings.get(n, []):
            print("##", heading)
        print(f"[{n}] {text}\n")
    print("-- end of the tab")


ARCHIVE = "https://rsarchive.org/Lectures/"


def find_words(pattern, volumes):
    """The English pages of volumes on the archive (GA113) whose text matches a pattern, and where."""
    for volume in volumes:
        index = f"{ARCHIVE}{volume}/"
        try:
            links = {urllib.parse.urljoin(index, link) for link in re.findall(r'href="([^"#]+\.html)"', fetch(index))}
        except OSError as error:
            print(f"{volume}: {error}")
            continue
        links = sorted(link for link in links if link.startswith(index) and "/German/" not in link)
        print(f"{volume}: {len(links)} pages", flush=True)
        for link in links:
            try:
                found = load(link)
            except OSError as error:            # an index may link to a page that is gone
                print(f"  {link.removeprefix(ARCHIVE)}: {error}")
                continue
            hits = [n for n, text in enumerate(found.paragraphs, 1) if re.search(pattern, text, re.I)]
            if hits:
                print(f"  {link.removeprefix(ARCHIVE)} ¶{', '.join(map(str, hits))} "
                      f"of {len(found.paragraphs)}: {title(found)}", flush=True)


def plain(text):
    return re.sub(r"\W+", " ", text.lower()).strip()


def paragraphs(card):
    return [int(p) for p in card[2].split(", ")]


def words_of(text):
    return re.findall(r"[^\W_]+", text.lower())


def runs(text, length):
    """Every run of so many words in a text."""
    words = words_of(text)
    return {tuple(words[i:i + length]) for i in range(len(words) - length + 1)}


SMALL = set("that this with from what when they them their have been were only into than which more like "
            "through other those these would being what itself".split())


def check(data, tab):
    """Prints what is wrong (ERROR) or worth a look (look:), and returns the number of errors."""
    rows = cards(data, tab)
    errors = 0

    def error(text):
        nonlocal errors
        errors += 1
        print(f"  ERROR {text}")

    print(f"{tab['name']}: {len(rows)} cards")
    allowed = covered(data, tab)
    text = page(data, tab).paragraphs
    good = []
    for row in rows:
        if len(row) != 3 or not all(cell == cell.strip() and cell for cell in row):
            error(f"not question, answer, paragraphs: {row}")
        elif not re.fullmatch(r"\d+(, \d+)*", row[2]) or not all(p in allowed for p in paragraphs(row)):
            error(f"paragraphs outside {allowed.start}-{allowed.stop - 1}: {row}")
        else:
            good.append(row)
    for side, label in ((0, "question"), (1, "answer")):
        seen = {}
        for row in good:
            if plain(row[side]) in seen:
                error(f"same {label} twice: {row[side]}")
            seen[plain(row[side])] = row
    # A text in the public domain (the King James Bible) may be quoted.
    copied = set() if data.get("public") else set().union(*(runs(text[n - 1], COPIED) for n in allowed))
    for row in good:
        for cell in row[:2]:
            if runs(cell, COPIED) & copied:
                print(f"  look: {COPIED} words in a row from the text: {cell}")
        if len(row[0]) > 160 or len(row[1]) > 90:
            print(f"  look: long: {row[0]} -> {row[1]}")
        # Cards spell the KJV's æ as ae, so that it can be typed.
        stems = {w[:5] for p in paragraphs(row) for w in re.findall(r"[^\W\d_]{4,}", text[p - 1].lower().replace("æ", "ae"))}
        words = [w for w in re.findall(r"[^\W\d_]{4,}", row[1].lower()) if w not in SMALL]
        missing = [w for w in words if w[:5] not in stems]
        # An English card on a text in another language (tools/medieval's Latin) cannot match its words.
        if words and len(missing) * 2 >= len(words) and data.get("language", "en") == "en":
            print(f"  look: not in paragraph {row[2]}: {missing}: {row[0]} -> {row[1]}")
        # An answer a question spells out needs no knowledge.
        content = [w for w in words if len(w) > 4]
        if content and all(w in plain(row[0]).split() for w in content):
            print(f"  look: the question says it: {row[0]} -> {row[1]}")
        for other in good:
            if other is not row and f" {plain(row[1])} " in f" {plain(other[1])} ":
                print(f"  look: overlap: {row[1]!r} is inside {other[1]!r}")
    return errors


def review(data, tab, start):
    """Each paragraph once, with the cards that cite it first; "no card" where none cites it at all."""
    text = page(data, tab).paragraphs
    rows = cards(data, tab)
    cited = {p for row in rows for p in paragraphs(row)}
    words = 0
    for n in covered(data, tab):
        if n < int(start or 0):
            continue
        mine = [row for row in rows if paragraphs(row)[0] == n]
        size = len(text[n - 1].split()) + sum(len(" ".join(row).split()) for row in mine)
        if words and words + size > CHUNK - 600:
            print(f"-- more: review again from {n}")
            return
        words += size
        print(f"[{n}] {text[n - 1]}")
        if n not in cited:
            print("   (no card)")
        for question, answer, places in mine:
            print(f"   Q {question}\n   A {answer}" + (f"   ({places})" if places != str(n) else ""))
        print()
    print("-- end of the tab")


def sheet(rows, text=()):
    """A tab: the cards' question and answer in columns A and B, and the text to read with the
    quiz, if any, a paragraph a row in column C (the app's Read the text)."""
    cell = lambda ref, value: f'<c r="{ref}" t="inlineStr"><is><t>{escape(value)}</t></is></c>'
    body = "".join(
        f'<row r="{n}">'
        + (cell(f"A{n}", rows[n - 1][0]) + cell(f"B{n}", rows[n - 1][1]) if n <= len(rows) else "")
        + (cell(f"C{n}", text[n - 1]) if n <= len(text) else "")
        + "</row>"
        for n in range(1, max(len(rows), len(text)) + 1))
    third = '<col min="3" max="3" width="90" customWidth="1"/>' if text else ""
    return ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f'<cols><col min="1" max="1" width="90" customWidth="1"/><col min="2" max="2" width="60" customWidth="1"/>{third}</cols>'
            f"<sheetData>{body}</sheetData></worksheet>")


def text_of(data, tab):
    """A tab's text to read in the app, a paragraph each: none here (tools/reading gives its tales')."""
    return []


def build(data):
    tabs = [(tab["name"], cards(data, tab), text_of(data, tab)) for tab in data["tabs"]]
    assert all(rows for _, rows, _ in tabs), "a tab has no cards"
    workbook(SAMPLES / data["file"], tabs)


def workbook(path, tabs):
    """An .xlsx file of (tab name, [(question, answer, ...)][, text]): the first two columns, and
    the text, a list of paragraphs, in the third."""
    numbers = range(1, len(tabs) + 1)
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    files = {
        "[Content_Types].xml": '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{n}.xml" '
                  'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for n in numbers)
        + "</Types>",
        "_rels/.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{rel}"><sheets>'
        + "".join(f'<sheet name="{escape(tab[0])}" sheetId="{n}" r:id="rId{n}"/>' for n, tab in zip(numbers, tabs))
        + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Id="rId{n}" Type="{rel}/worksheet" Target="worksheets/sheet{n}.xml"/>' for n in numbers)
        + "</Relationships>",
        **{f"xl/worksheets/sheet{n}.xml": sheet(*tab[1:]) for n, tab in zip(numbers, tabs)},
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for name, xml in files.items():
            # A fixed date, so the same questions give the same file.
            out.writestr(zipfile.ZipInfo(name, (2026, 11, 28, 0, 0, 0)),
                         '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + xml, zipfile.ZIP_DEFLATED)
    print(path.name, sum(len(tab[1]) for tab in tabs), "cards in", len(tabs), "tabs")


def main(command, *args):
    if command == "build":
        for name in args or sorted(p.parent.name for p in HERE.glob("*/book.json")):
            build(book(name))
        return
    if command == "find":
        find_words(args[0], args[1:])
        return
    data = book(args[0])
    tabs = [find(data, args[1])] if len(args) > 1 else data["tabs"]
    if command == "tabs":
        for tab in tabs:
            numbers = covered(data, tab)
            words = sum(len(page(data, tab).paragraphs[n - 1].split()) for n in numbers)
            parts = tab["page"].split()
            where = parts[0] if len(parts) == 1 else f"{len(parts)} passages"
            print(f"{tab['id']:4} {tab['name']:31} {where:22} ¶{numbers[0]}-{numbers[-1]} "
                  f"{words} words, {len(cards(data, tab))} cards")
    elif command == "check":
        if sum(check(data, tab) for tab in tabs):
            sys.exit(1)
    elif command == "read":
        read(data, tabs[0], args[2] if len(args) > 2 else None)
    elif command == "review":
        review(data, tabs[0], args[2] if len(args) > 2 else None)
    else:
        {"outline": outline}[command](data, tabs[0])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:])
