"""Quizzes on Manly P. Hall's books in the public domain in the United States: The Initiates of
the Flame (1922), The Lost Keys of Masonry (1923), The Secret Teachings of All Ages (1928) and
Lectures on Ancient Philosophy (1929). The commands of tools/steiner/quiz.py, for these books;
each is a folder (flame, keys, sta, lectures) whose book.json names its workbook, its source and
its tabs; a card's "paragraphs" are the text's paragraphs, numbered from 1 in each chapter, the
pictures' captions among them.

  hall.py tabs    <book>                 the tabs, with paragraphs, words and cards
  hall.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  hall.py read    <book> <tab> [from[-to]]   their text
  hall.py check   <book> [tab]           format, overlaps, and answers against their paragraphs
  hall.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  hall.py build   [book ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)
  hall.py chapters <book>                the lines in capitals that can start a chapter

The text is archive.org's reading of a scan, or Project Gutenberg's, fetched once into cache/
(git-ignored)."""
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"
AGENT = {"User-Agent": "quiz-tools"}

# The scan's own headers, the book's title or its author over every page.
HEADER = re.compile(r"THE SECRET\s+TEACHINGS\s+O. A\w{4,7}|Manly Palmer Hall")
NUMBER = re.compile(r"[\dilOo ]{1,5}")
PAGE = re.compile(r"[\dIilJOoSZ|\]\[.,' ]{1,5}")

# What the scan misreads again and again: rn as m, and the ligatures æ and œ.
MISREAD = {
    "modem": "modern", "Modem": "Modern", "modems": "moderns", "decamate": "decarnate", "bom": "born", "tenn": "term",
    "fonn": "form", "fonned": "formed", "Hennetic": "Hermetic", "Tons": "Æons", "TEgis": "Ægis", "JEgyptiacus": "Ægyptiacus",
    "Aigyptiacus": "Ægyptiacus", "Aineid": "Æneid", "Phsedo": "Phædo", "Phcedo": "Phædo", "Manichceism": "Manichæism",
    "Manichseism": "Manichæism", "Manichsean": "Manichæan", "Encyclopcedia": "Encyclopædia", "Timceus": "Timæus",
    "cether": "æther", "cethereal": "æthereal", "dcemon": "dæmon", "mediasval": "mediæval", "Mediasval": "Mediæval",
    "Scarabceus": "Scarabæus", "Urseus": "Uræus", "urseus": "uræus", "urasus": "uræus", "urceus": "uræus", "Urceus": "Uræus",
    "PHCENIX": "PHŒNIX", "Phcenician": "Phœnician", "Musceum": "Musæum", "Nymphse": "Nymphæ", "Undinse": "Undinæ",
    "larvce": "larvæ", "therapeutce": "therapeutæ", "archceus": "archæus", "archasus": "archæus", "archseus": "archæus",
    "Cassar": "Cæsar", "Irenseus": "Irenæus", "Irenasus": "Irenæus", "Iranasus": "Irenæus", "Ptolemseus": "Ptolemæus",
    "Naudseus": "Naudæus", "Judasa": "Judæa", "Judsea": "Judæa", "lifel": "life!",
}


def cached(item):
    """An archive.org text (or the one at a full address), fetched once into cache/."""
    path = CACHE / (re.sub(r"\W+", "-", item).strip("-") + ".txt")
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        url = item if item.startswith("https://") else "https://archive.org/download/" + urllib.parse.quote(item)
        request = urllib.request.Request(url, headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    return path.read_text("utf-8")


def lines_of(item):
    text = cached(item).replace("\r\n", "\n")
    if item.startswith("https://www.gutenberg.org/"):
        text = gutenberg(text)
    return [re.sub(r"\s+", " ", line).strip() for line in text.split("\n")]


def gutenberg(text):
    """Project Gutenberg's text without its marks for italics and bold, a picture's title and
    caption as one paragraph, "[Picture: TITLE] ...", and pictures without either left out."""
    def picture(found):
        title, _, caption = found.group(1).strip().partition(":\n")
        return f"[Picture: {title.strip()}] " + " ".join(caption.split()) if title else ""

    text = re.sub(r"\[Illustration:?([^\]]*)\]", picture, text)
    return re.sub(r"(?<!\w)[_=]|[_=](?!\w)", "", text)


def capitals(line):
    return bool(re.search(r"[A-Z]{3}", line)) and line == line.upper()


def mend(lines, words):
    """A paragraph's lines as one text. A word broken at a line's end ("affec-" "tion") is
    joined, keeping the hyphen where the text writes the word with one elsewhere."""
    text = lines[0]
    for line in lines[1:]:
        found = re.search(r"([A-Za-z]+)-$", text)
        after = re.match(r"[A-Za-z]+", line)
        if found and after:
            joined = (found.group(1) + after.group(0)).lower()
            hyphened = f"{found.group(1)}-{after.group(0)}".lower()
            text = text + line if words[hyphened] > 0 and words[joined] == 0 else text[:-1] + line
        else:
            text += " " + line
    text = re.sub(r"(?<!\w)/E(?=[A-Za-z])", "Æ", re.sub(r"\bCE(?=[a-z]{3}|DIP)", "Œ", text))
    return re.sub(r"[A-Za-z]+", lambda m: MISREAD.get(m.group(0), m.group(0)), text)


def junk(block):
    """Whether a block is what the scan made of the letters in a picture: mostly no words."""
    words = " ".join(block).split()
    plain = [w for w in words if re.fullmatch(r"[“‘\"'(\[]*([A-Z]?[a-z]+([-’'][A-Za-z]+)*|[A-Z]+|\d+(-\d+)?)[.,;:!?)\]\"'”’]*", w)]
    letters = [w for w in plain if len(w) == 1]
    return len(plain) - len(letters) < len(words) * 0.45


def blocks_of(lines):
    """The text's blocks: (kind, lines, blank lines before it), without the pages' headers and
    numbers. A kind is "page" (a page break), "title" (capitals) or "text"."""
    blocks, block, blank = [], [], 0
    for line in lines + [""]:
        if line and not HEADER.fullmatch(line) and not (not block and NUMBER.fullmatch(line)):
            block.append(line)
            continue
        if block:
            kind = "title" if all(capitals(one) for one in block) else "text"
            if kind == "title" or not junk(block):
                blocks.append((kind, block, blank))
            block, blank = [], 0
        if line:
            blocks.append(("page", [], 0))
            blank = 2
        else:
            blank += 1
    return blocks


def place(lines, heading):
    name, _, number = heading.partition("#")
    return [i for i, line in enumerate(lines) if line == name][int(number or 1) - 1]


def chapter(item, start, until, opening):
    """A chapter's paragraphs and headings: from the line that reads `start` up to the one that
    reads `until` ("SECRET SOCIETIES#2" is the second such line). `opening` is how it begins, as
    the scan has it and as it reads: a chapter's first letter is a picture. A picture's caption
    (a title in capitals that ends with a full stop, and what stands close under it in lines
    longer or shorter than the body's) is one paragraph, "[Picture: TITLE] ...", put after the paragraph it interrupts."""
    lines = lines_of(item)
    words = Counter(w.lower() for line in lines for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", line))
    first = place(lines, start)
    end = place(lines, until)
    found = quiz.Page()
    caption, waiting, broken = None, [], False
    paragraphs = found.paragraphs

    def rest():
        """Puts the captions that waited for the end of a paragraph after it."""
        paragraphs.extend(waiting)
        waiting.clear()

    def finish():
        nonlocal caption
        if caption:
            waiting.append(f"[Picture: {caption[0]}] " + " / ".join(caption[1:]))
            caption = None

    for kind, block, blank in blocks_of(lines[first + 1:end]):
        if kind == "page":
            finish()
            broken = bool(paragraphs) and not re.search(r"[.!?:;)\"'”’\]]$", paragraphs[-1])
            continue
        text = mend(block, words)
        if caption and blank < 2 and not 76 <= max(map(len, block)) <= 98:
            caption.append(text)
        elif kind == "title" and text.endswith("."):
            finish()
            caption = [text.rstrip(".")]
        elif kind == "title":
            finish()
            rest()
            found.headings.setdefault(len(paragraphs) + 1, []).append(text)
        else:
            finish()
            if paragraphs and not found.headings.get(len(paragraphs) + 1) and (broken or text[0].islower()):
                paragraphs[-1] = mend([paragraphs[-1], text], words)
            else:
                if not paragraphs or not broken:
                    rest()
                paragraphs.append(text)
            broken = not re.search(r"[.!?:;)\"'”’\]]$", text)
            if not broken:
                rest()
    finish()
    rest()
    misread, _, right = opening.partition(" > ")
    at = paragraphs[0].index(misread)
    paragraphs[0] = right + paragraphs[0][at + len(misread):]
    return found


def letters(line):
    return re.sub(r"[^A-Z]", "", line.upper())


def header(line, heads):
    """Whether a line is a page's head: a book's or a chapter's title in capitals, however the
    scan has read it, with or without the page's number."""
    written = re.sub(r"[^A-Za-z]", "", line)
    return sum(c.isupper() for c in written) > len(written) * 0.75 and any(
        SequenceMatcher(None, letters(line), letters(head), autojunk=False).ratio() > 0.8 for head in heads)


def join(lines, words):
    """Lines as one text. A word broken at a line's end is joined, keeping the hyphen where the
    text has the word with one elsewhere, or has its two halves as words and never the whole."""
    text = lines[0]
    for line in lines[1:]:
        found, after = re.search(r"([A-Za-z]+)-$", text), re.match(r"[A-Za-z]+", line)
        if found and after:
            halves = [found.group(1).lower(), after.group(0).lower()]
            whole = words["".join(halves)]
            hyphened = words["-".join(halves)] > whole or (not whole and all(words[half] > 2 for half in halves))
            text = text + line if hyphened else text[:-1] + line
        else:
            text += " " + line
    return text


def corrected(text, misread):
    """A text with what the scan misreads put right: book.json's "misread", and /E for Æ."""
    text = re.sub(r"(?<!\w)/E(?=[A-Za-z])", "Æ", text)
    if not misread:
        return text
    wrong = "|".join(re.escape(one) for one in sorted(misread, key=len, reverse=True))
    return re.sub(rf"(?<!\w)(?:{wrong})(?!\w)", lambda found: misread[found.group(0)], text)


ENDED = re.compile(r"[.!?:;)\"'”’\]*]$")


def section(found, data, lines, words, part):
    """Adds to a chapter one stretch of its text: from the line that reads "start" up to the one
    that reads "until", under the heading "title". "opening" is how it begins, as the scan has it
    and as it reads. With "picture", the stretch is a picture's caption, one paragraph."""
    first, end = place(lines, part["start"]) + 1, place(lines, part["until"])
    heads = data.get("heads", [])
    blocks, block = [], []
    for line in lines[first:end] + [""]:
        if line and not header(line, heads) and not (heads and not block and PAGE.fullmatch(line)):
            block.append(line)
        elif block:
            if not heads or not junk(block):
                blocks.append(block)
            block = []
    texts, notes = [], []
    for block in blocks:
        text = join(block, words)
        if heads and text.startswith("*"):          # a footnote, put after the paragraph it stands in
            notes.append(text)
        elif heads and texts and (text[0].islower() or not ENDED.search(texts[-1])):
            texts[-1] = join([texts[-1], text], words)
        else:
            texts += notes + [text]
            notes = []
    texts = [corrected(text, data.get("misread")) for text in texts + notes]
    if "opening" in part:
        scanned, _, right = part["opening"].partition(" > ")
        assert scanned in texts[0][:80], f"{scanned!r} does not open {texts[0][:80]!r}"
        texts[0] = right + texts[0][texts[0].index(scanned) + len(scanned):]
    if part.get("picture"):
        texts = [f"[Picture: {part['title']}] " + " / ".join(texts)]
    else:
        found.headings.setdefault(len(found.paragraphs) + 1, []).append(part["title"])
    found.paragraphs += texts


sources = {}


def sections(data, name):
    """A chapter that book.json gives as a list of stretches, with its paragraphs numbered through."""
    if data["source"] not in sources:
        lines = lines_of(data["source"])
        words = Counter(re.findall(r"[a-z]+(?:-[a-z]+)*", "\n".join(lines).lower()))
        sources[data["source"]] = lines, words
    lines, words = sources[data["source"]]
    found = quiz.Page()
    for part in data["chapters"][name]:
        section(found, data, lines, words, part)
    return found


chapters = {}


def page(data, tab):
    """A tab's chapter, its paragraphs numbered from 1 (a tab's "from" and "to" take a part)."""
    if "chapters" in data:
        key = (data["source"], tab["chapter"])
        if key not in chapters:
            chapters[key] = sections(data, tab["chapter"])
        return chapters[key]
    key = (data["source"], tab["start"], tab["until"], tab["opening"])
    if key not in chapters:
        chapters[key] = chapter(*key)
    return chapters[key]


quiz.page = page


def tabs(name):
    data = quiz.book(name)
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        paragraphs = page(data, tab).paragraphs
        words = sum(len(paragraphs[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab)) if (HERE / name / f"{tab['id']}.tsv").exists() else 0
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} of {len(paragraphs)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    elif sys.argv[1] == "chapters":
        for number, line in enumerate(lines_of(quiz.book(sys.argv[2])["source"])):
            if capitals(line) and not line.endswith(".") and not HEADER.fullmatch(line):
                print(number, line)
    else:
        quiz.main(*sys.argv[1:])
