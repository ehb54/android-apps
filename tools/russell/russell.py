"""Quizzes on Walter Russell's The Universal One (volume 1, 1926), in the public domain in the
United States. The commands of tools/steiner/quiz.py, for this book: its folder (universal) has
a book.json that names the workbook, the source and the tabs; a card's "paragraphs" are the
text's paragraphs, numbered from 1 in each tab.

  russell.py tabs    <book>                 the tabs, with paragraphs, words and cards
  russell.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  russell.py read    <book> <tab> [from[-to]]   their text
  russell.py check   <book> [tab]           format, overlaps, Russell's name, and answers against their paragraphs
  russell.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  russell.py build   [book ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)
  russell.py same    <book>                 questions and answers that come near each other in two tabs

The text is archive.org's reading of a scan, fetched once into cache/ (git-ignored)."""
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"
AGENT = {"User-Agent": "quiz-tools"}

# The scan reads c as e and L or F as E all through the book; `mended` puts those right where the
# book has the right word elsewhere. These are the ones that rule cannot settle.
MISREAD = {
    "ean": "can", "Eet": "Let", "Eike": "Like", "Eikewise": "Likewise", "Eife": "Life", "Eove": "Love", "Eor": "For",
    "Lor": "For", "Erom": "From", "Lrom": "From", "Eorces": "Forces", "Eorm": "Form", "Eurther": "Further",
    "Eurthermore": "Furthermore", "Erst": "First", "trae": "true", "Trae": "True", "trath": "truth", "Trath": "Truth",
    "stractures": "structures", "stmcture": "structure", "instraments": "instruments", "Scienee": "Science",
    "servie": "service", "serviee": "service", "advaneed": "advanced", "annointing": "anointing",
    "architeet": "architect", "aseertained": "ascertained", "aspeets": "aspects", "Areturus": "Arcturus",
    "Atomie": "Atomic", "atomie": "atomic", "aeeelerations": "accelerations", "aetivities": "activities",
    "beseeehes": "beseeches", "caleulating": "calculating", "ealculating": "calculating", "eareful": "careful",
    "deelares": "declares", "deeeptive": "deceptive", "deifie": "deific", "distinetive": "distinctive",
    "eeeentrieally": "eccentrically", "eohere": "cohere", "erashing": "crashing", "eruel": "cruel", "eut": "cut",
    "Exaetly": "Exactly", "froin": "from", "tme": "true", "tbe": "the", "gyroscopieally": "gyroscopically",
    "inelusiveness": "inclusiveness", "infaney": "infancy", "insignifieant": "insignificant", "instinet": "instinct",
    "Induetion": "Induction", "kinetie": "kinetic", "Reeollection": "Recollection", "reeognition": "recognition",
    "sanetuary": "sanctuary", "undiseovered": "undiscovered", "optfie": "of the", "persistance": "persistence",
    "resistence": "resistance", "berylium": "beryllium", "berilium": "beryllium", "oppoposites": "opposites",
    "eleinents": "elements", "elementa": "elements", "deeelerative": "decelerative", "modem": "modern", "Thu": "This",
    "electricaly": "electrically", "Eight": "Light", "bom": "born", "raid": "mid", "genera": "genero",
    "attracu": "attracts", "erxergy": "energy", "nuckal": "nucleal", "grayitatively": "gravitatively",
    "equalition": "equalization", "ejfect": "effect", "inductiye": "inductive", "raddiates": "radiates",
    "crystalliVption": "crystallization", "NaCI": "NaCl", "Nal": "NaI", "fromthe": "from the", "rharging": "charging",
    "oftranslating": "of translating", "planetin": "planet in", "powertime": "power-time", "speedtime": "speed-time",
    "inopposition": "in-opposition", "Lodies": "Bodies", "Cexpression": "expression",
    "prepondetance": "preponderance",
}
WORD = re.compile(r"[A-Za-z]+")
# What the copy's typist wrote where the printed page could not be read.
GAP = re.compile(r"\s*\.?\s*(One column not readable in scan!*|Unreadable lines?\.?|missing words in scan\.?)")


def cached(item):
    """An archive.org text, fetched once into cache/."""
    path = CACHE / (re.sub(r"\W+", "-", item).strip("-") + ".txt")
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        request = urllib.request.Request("https://archive.org/download/" + urllib.parse.quote(item), headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    return path.read_text("utf-8")


def pages_of(item):
    """The scan's pages: number to lines. "Page 21" stands at the foot of each."""
    pages, lines = {}, []
    for line in cached(item).replace("\r\n", "\n").split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        foot = re.fullmatch(r"(?:- )?Page (\d+)(?: -)?", line)
        if foot:
            pages[int(foot.group(1))] = lines
            lines = []
        else:
            lines.append(line)
    return pages


def blocks(lines):
    """A page's blocks of lines, divided by blank lines."""
    found = [[]]
    for line in lines:
        if line:
            found[-1].append(line)
        elif found[-1]:
            found.append([])
    return [block for block in found if block]


def capitals(text):
    return bool(re.search(r"[A-Z]{3}", text)) and text == text.upper()


class Text:
    """The book's pages, with what is needed to mend its words."""

    def __init__(self, data):
        self.pages = pages_of(data["source"])
        self.charts = {int(n) for n in data["charts"]}
        self.tables = {int(n) for n in data["tables"]}
        self.words = Counter(w for n, lines in self.pages.items() if n not in self.charts | self.tables
                             for w in WORD.findall(" ".join(lines)))
        self.known = {w.lower() for w, times in self.words.items() if times > 1 and len(w) > 1} | {"a"}
        self.right = {}

    def mended(self, word):
        """A word as it should read: c for e where that gives a word the book has more often."""
        if word in MISREAD:
            return MISREAD[word]
        if word not in self.right:
            places = [i for i, letter in enumerate(word) if letter == "e"]
            best = word
            if 0 < len(places) < 8 and word not in ("ear", "ease"):
                for letters in product("ec", repeat=len(places)):
                    other = list(word)
                    for place, letter in zip(places, letters):
                        other[place] = letter
                    other = "".join(other)
                    if self.words[other] > self.words[best]:
                        best = other
            self.right[word] = best
        return self.right[word]

    def join(self, lines):
        """Lines as one text, with words broken at a line's end or by the scan put together."""
        text = lines[0]
        for line in lines[1:]:
            if text.endswith("¬"):
                text = text[:-1] + line
                continue
            before, after = re.search(r"([A-Za-z]+)-$", text), WORD.match(line)
            if before and after:
                whole = before.group(1) + after.group(0)
                text = text[:-1] + line if self.words[whole] or self.words[whole.lower()] else text + line
            else:
                text += " " + line
        text = re.sub(r"(?<=[a-z]) z (?=[a-z])", "z", re.sub(r"¬ ?", "", text))     # "materiali z ation"
        for part in ("mi", "li mi", "mi c"):        # "fa mi liar", "li mi tations"
            text = re.sub(rf"\b([A-Za-z]*) ?\b{part}\b ?([A-Za-z]*)", self.closed(part), text)
        text = WORD.sub(lambda m: self.mended(m.group(0)), text)
        text = GAP.sub(" [words lost in the copy]", text)
        return re.sub(r"\s+([,;.])(?=\s|$)", r"\1", re.sub(r"\s+", " ", text)).strip()

    def closed(self, part):
        middle = part.replace(" ", "")

        def close(match):
            before, after = match.groups()
            for whole, spaced in ((before + middle + after, "{0}"), (middle + after, f"{before} {{0}}"),
                                  (before + middle, f"{{0}} {after}")):
                if self.words[whole] or self.words[whole.lower()]:
                    return spaced.format(whole).strip()
            return match.group(0)
        return close

    def readable(self, text):
        """Whether a passage on a chart was read well enough to use: nearly all of it words of the book."""
        words = WORD.findall(text)
        return len(words) > 11 and sum(w.lower() in self.known for w in words) > len(words) * 0.86


texts = {}
found_tabs = {}


def text(data):
    if data["source"] not in texts:
        texts[data["source"]] = Text(data)
    return texts[data["source"]]


def page(data, tab):
    """A tab's paragraphs, from its first page to its last. A page of the book is text, or a chart, whose
    words the scan mostly could not read: of a chart only the passages it read well are here, each a
    paragraph "[Chart, page 24] ...", and a table is one paragraph as it was read, "[Table, page 131]
    ...". They stand after the paragraph they interrupt. A line in capitals is a heading."""
    if tab["id"] in found_tabs:
        return found_tabs[tab["id"]]
    source, found = text(data), quiz.Page()
    paragraphs, waiting = found.paragraphs, []

    def ended():
        return not paragraphs or bool(re.search(r"[.!?:;)\"'”’\]]$", paragraphs[-1]))

    def rest():
        paragraphs.extend(waiting)
        waiting.clear()

    for number in range(tab["first"], tab["last"] + 1):
        if number in data["skip"]:
            continue
        lines = source.pages[number]
        if number in source.tables:
            told = [passage for passage in map(source.join, blocks(lines)) if source.readable(passage)]
            rows = [passage for passage in map(source.join, blocks(lines)) if passage not in told]
            waiting.append(f"[Table, page {number}] " + " | ".join(rows))
            waiting += [f"[Page {number}] {passage}" for passage in told]
            continue
        for block in blocks(lines):
            passage = source.join(block)
            if number in source.charts:
                if source.readable(passage):
                    waiting.append(f"[Chart, page {number}] {passage}")
                continue
            if passage == "CONTENTS" or of_a_drawing(source, passage):
                continue
            if capitals(passage):
                rest()
                found.headings.setdefault(len(paragraphs) + 1, []).append(passage)
                continue
            fresh = len(paragraphs) + 1 in found.headings or re.match(r"\d{1,3}\. [A-Z]", passage)      # a numbered law
            if paragraphs and not fresh and (not ended() or passage[0].islower()):
                paragraphs[-1] = source.join([paragraphs[-1], passage])
            else:
                rest()
                paragraphs.append(passage)
            if ended():
                rest()
    rest()
    for misread, right in tab.get("mend", {}).items():
        places = [n for n, paragraph in enumerate(paragraphs) if misread in paragraph]
        assert places, f"{tab['id']}: {misread!r} is not in the text"
        for n in places:
            paragraphs[n] = paragraphs[n].replace(misread, right)
    found_tabs[tab["id"]] = found
    return found


def of_a_drawing(source, passage):
    """Whether a block is what the scan made of a drawing or a formula: hardly a word of the book in it."""
    if re.fullmatch(r'"?[A-Z][a-z]+( [a-z]+)+[.?!]"?', passage):
        return False
    words = [w for w in WORD.findall(passage) if len(w) > 1]
    return bool(re.fullmatch("[IVX]*", passage)) or sum(w.lower() in source.known for w in words) * 2 <= len(words)


quiz.page = page
check_cards = quiz.check


def check(data, tab):
    """Nearly all of this physics is Russell's own and contradicts accepted science, so every question
    names him, and nobody learns it as established fact."""
    errors = check_cards(data, tab)
    for row in quiz.cards(data, tab):
        if "Russell" not in row[0]:
            errors += 1
            print(f"  ERROR does not name Russell: {row[0]}")
    return errors


quiz.check = check


def tabs(name):
    data = quiz.book(name)
    total = [0, 0]
    for tab in data["tabs"]:
        paragraphs = page(data, tab).paragraphs
        numbers = quiz.covered(data, tab)
        words = sum(len(paragraphs[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} pages {tab['first']}-{tab['last']}, ¶{numbers[0]}-{numbers[-1]} "
              f"of {len(paragraphs)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


SMALL = quiz.SMALL | set("russell system russells does what which according holds call calls the for".split())


def same(name):
    """Russell repeats himself: pairs of cards of two tabs that share most of their words."""
    data = quiz.book(name)
    rows = [(tab["id"], row, {w[:6] for w in quiz.words_of(row[0] + " " + row[1]) if len(w) > 3 and w not in SMALL})
            for tab in data["tabs"] for row in quiz.cards(data, tab)]
    pairs = []
    for i, (one, first, left) in enumerate(rows):
        for other, second, right in rows[i + 1:]:
            if one != other and left and right:
                pairs.append((len(left & right) / len(left | right), one, first, other, second))
    for share, one, first, other, second in sorted(pairs, key=lambda pair: -pair[0]):
        if share < 0.45:
            break
        print(f"{share:.2f}  {one} {first[0]} -> {first[1]}\n      {other} {second[0]} -> {second[1]}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] in ("tabs", "same"):
        {"tabs": tabs, "same": same}[sys.argv[1]](sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])
