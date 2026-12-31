"""Quizzes on H. P. Blavatsky's The Key to Theosophy (1889). The commands of
tools/steiner/quiz.py, for this book; the folder key holds its book.json, which names the
workbook, the source and the tabs. A card's "paragraphs" are numbered from 1 in each tab.

  key.py tabs                    the tabs, with paragraphs, words and cards
  key.py outline <tab>           a tab's paragraphs: number, words, first words
  key.py read    <tab> [from[-to]]   their text
  key.py check   [tab]           format, overlaps, and answers against their paragraphs
  key.py review  <tab> [from]    each paragraph with its cards, and which have none
  key.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)
  key.py headings                the headings the text has, for a tab's "start" and "until"

The text is Project Gutenberg's ebook 55618, the reprint of 1920 "Verbatim from the Original
Edition first published in 1889", fetched once into key/cache/ (git-ignored). `build` needs
only the cards."""
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "key"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}

SPEAKER = re.compile(r"(ENQUIRER|ENQ|THEOSOPHIST|THEO)\.(?: |$)")
ROMAN = r"(?:X?(?:IX|IV|V?I{0,3}))"
SECTION = re.compile(rf"({ROMAN})\.(?: (.+))?")

# What the transcription has wrong.
MEND = {
    "upwards to_Buddhi_": "upwards to _Buddhi_",
    "wherelies": "where lies",
    # This heading stands twice; the table of contents has the first one right.
    "SPIRITUALISM.\n\n ENQ. You speak of Theosophy and Occultism": "OCCULTISM.\n\n ENQ. You speak of Theosophy and Occultism",
}


def lines(source):
    """The book's lines, from its Preface to "FINIS", without the publisher's pages around them."""
    path = CACHE / source.rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(source, headers=AGENT), timeout=90).read())
    text = path.read_text("utf-8").lstrip("\ufeff").replace("\r\n", "\n")
    for wrong, right in MEND.items():
        text = text.replace(wrong, right)
    found = [line.rstrip() for line in text.split("\n")]
    first = found.index("PREFACE")
    return found[first:next(i for i, line in enumerate(found) if i > first and line.strip() == "FINIS.")]


def blocks(source):
    """The text's blocks, a list of lines each: what stands between blank lines."""
    block = []
    for line in lines(source) + [""]:
        if line:
            block.append(line)
        elif block:
            yield block
            block = []


def clean(text):
    """No marks for italics and bold, single spaces."""
    text = re.sub(r"(?<!\w)=(?=\S)(.+?)(?<=\S)=(?!\w)", r"\1", text.replace("_", ""))
    return re.sub(r"\s+", " ", text).strip()


def is_heading(block):
    text = " ".join(block)
    return not block[0].startswith(" ") and text == text.upper() and bool(re.search("[A-Z]{3}", text) or SECTION.fullmatch(text))


def table(block):
    """The "Theosophical division", a drawn table of three columns: its rows as (cell, cell, cell)."""
    rows = []
    for line in block:
        line = line.partition("{")[2] or line
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) != 3 or "SANSCRIT" in line or not any(cells):
            continue
        if cells[0].startswith("(_"):
            rows.append([[], [], []])
        for column, cell in zip(rows[-1], cells):
            column.append(cell)
    return [[clean(" ".join(column)) for column in row] for row in rows]


def definition(block):
    """A term and its meaning, side by side with a drawn brace: "THE HIGHER SELF is: Atma, ..."."""
    left, right = zip(*[(line.partition("{")[0], line.partition("{")[2]) for line in block])
    return clean(" ".join(left)) + ": " + clean(" ".join(right))


def book(source):
    """The whole book as (kind, text): "section" (I to XIV, PREFACE, CONCLUSION), "heading" and
    "text". A question and the beginning of its answer are one paragraph, "ENQ. ... / THEO. ...";
    a paragraph that goes on after it says whose words it is, "(THEO.)". A footnote follows the
    paragraph its number stands in."""
    found, notes, in_notes, speaker = [], {}, False, ""
    for block in blocks(source):
        first = block[0].strip()
        if re.fullmatch(r"[*\s]+", " ".join(block)) or first == "THE KEY TO THEOSOPHY.":
            continue
        if first == "FOOTNOTES:":
            in_notes = True
            continue
        if is_heading(block) and not first.startswith("["):
            text = " ".join(line.strip() for line in block)
            section = SECTION.fullmatch(text)
            in_notes = False
            if section or text in ("PREFACE", "CONCLUSION."):
                found.append(["section", text])
                speaker = ""
            elif found[-1][0] == "section" and SECTION.fullmatch(found[-1][1]) and not SECTION.fullmatch(found[-1][1]).group(2):
                found[-1][1] += " " + text      # "II." stands over its title
            else:
                found.append(["heading", text])
            continue
        if in_notes:
            number = re.match(r"\[(\d+)\] ", first)
            if number:
                last = int(number.group(1))
                notes[last] = clean(" ".join(block))[len(number.group(0)):]
            else:
                notes[last] += " " + clean(" ".join(block))
            continue
        if "|" in "".join(block):
            rows = [" | ".join(row) for row in table(block)]
            if rows:
                part = "The Lower Quaternary" if "Rupa" in rows[0] else "The Upper Imperishable Triad"
                found.append(["text", f"[Table: {part}: Sanscrit terms | exoteric meaning | explanatory] " + " / ".join(rows)])
            continue
        if re.fullmatch(r"[-\s]+", "".join(block)):
            continue
        if sum("{" in line for line in block) > 2:
            found.append(["text", definition(block)])
            continue
        verse = min(len(line) - len(line.lstrip()) for line in block) >= 10
        text = clean((" / " if verse else " ").join(line.strip() for line in block))
        spoken = SPEAKER.match(text)
        if spoken:
            now = "ENQ" if spoken.group(1).startswith("ENQ") else "THEO"
            text = f"{now}. {text[spoken.end():]}".strip()
            if now == "THEO" and speaker == "ENQ" and found[-1][0] == "text":
                found[-1][1] += " / " + text
            else:
                found.append(["text", text])
            speaker = now
        elif verse and found[-1][0] == "text":
            found[-1][1] += " / " + text
        else:
            found.append(["text", f"({speaker}.) {text}" if speaker else text])
    whole = []
    for kind, text in found:
        whole.append((kind, text))
        for number in re.findall(r"\[(\d+)\]", text):
            if int(number) in notes:
                whole.append(("text", f"[Footnote {number}] {notes.pop(int(number))}"))
    assert not notes, f"footnotes without a place: {sorted(notes)}"
    return whole


books, pages = {}, {}


def page(data, tab):
    """A tab's text: from the heading that reads `start` (or begins with it) up to the one that
    reads `until`, or the next section; with "from" and "to" a part of it."""
    key = (tab["start"], tab.get("until"))
    if key not in pages:
        source = data["source"]
        if source not in books:
            books[source] = book(source)
        whole = books[source]
        first = next(i for i, (kind, text) in enumerate(whole) if kind != "text" and text.startswith(tab["start"]))
        found = pages[key] = quiz.Page()
        for i, (kind, text) in enumerate(whole[first:]):
            if i and kind != "text" and (text.startswith(tab["until"]) if tab.get("until") else kind == "section"):
                break
            if kind == "text":
                found.paragraphs.append(text)
            else:
                found.headings.setdefault(len(found.paragraphs) + 1, []).append(text)
    return pages[key]


quiz.page = page


def plain(text):
    """Text without its accents, as cards spell the book's words so that they can be typed
    (Pranâ as Prana, Judæus as Judaeus)."""
    text = text.replace("æ", "ae").replace("œ", "oe").replace("Æ", "Ae").replace("Œ", "Oe")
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
    elif command == "headings":
        for kind, text in book(quiz.book(BOOK)["source"]):
            if kind != "text":
                print("" if kind == "section" else "   ", text)
    elif command == "build":
        quiz.build(quiz.book(BOOK))
    else:
        quiz.main(command, BOOK, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")
