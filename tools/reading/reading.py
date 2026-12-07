"""German reading quizzes, all in German: questions on fairy tales, legends and myths from
Project Gutenberg's German books, a workbook per level. The commands of tools/steiner/quiz.py,
for texts cut out of Gutenberg books; each level is a folder (level1) whose book.json names its
workbook and its tabs, one tale (or a few short ones) each; a card's "paragraphs" are the
tale's paragraphs, numbered from 1.

  reading.py tabs    <level>                 the tabs, with paragraphs, words and cards
  reading.py outline <level> <tab>           a tale's paragraphs: number, words, first words
  reading.py read    <level> <tab> [from[-to]]   their text, in today's spelling
  reading.py check   <level> [tab]           format, overlaps, and answers against their paragraphs
  reading.py review  <level> <tab> [from]    each paragraph with its cards, and which have none
  reading.py build   [level ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)
  reading.py rank    [level ...]             how hard each tab's text is (see README.md)
  reading.py lines   <gutenberg-id> <pattern>    the book's lines that match, to find a tale's start

Books are fetched once into cache/ (git-ignored); they are in the public domain."""
import json
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"


def number(level, place):
    """What the names of a level's quizzes start with: "1.2" for level 1's second tale, as
    book.json lists them from easiest to hardest, and "1.0" for the level's words (vocab.py).
    The app lists a group's quizzes by name, so a level's words come first, then its tales in
    that order, each after its own new words: "1.2a Words", "1.2b Rotkäppchen". A level of
    more than 9 tales numbers them with two digits ("1.01b")."""
    digits = len(str(len(BOOK(level)["tabs"])))
    return f"{level.removeprefix('level')}.{place:0{digits}}"


def book(name):
    data = BOOK(name)
    for place, tab in enumerate(data["tabs"], 1):
        assert tab["name"].startswith(number(name, place) + "b "), \
            f"{tab['name']}: the name of tab {place} starts with {number(name, place)}b"
    return data


BOOK, quiz.book = quiz.book, book

# The books whose words count as common for `rank`: Grimm's tales and legends, Bechstein,
# Andersen, Hauff and Herzog's Germanic myths, some 800,000 words.
REFERENCE = [77905, 76558, 63465, 19163, 6638, 6639, 6640, 56192]
COMMON = 2000       # the commonest word forms of the reference books


def book_text(number):
    """A Gutenberg book's text, between its header and its footer, kept in cache/."""
    path = CACHE / f"pg{number}.txt"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        url = f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt"
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
    raw = path.read_text("utf-8").replace("\r\n", "\n")
    start = re.search(r"\*\*\* START OF.*\*\*\*", raw)
    end = re.search(r"\*\*\* END OF.*\*\*\*", raw)
    return raw[start.end() if start else 0:end.start() if end else len(raw)]


def spelling_rules():
    """Today's spelling: the word lists' shared table (tools/wordlists/oldspelling.tsv), then
    this folder's own spelling.tsv, read the same way: rules are case-sensitive, and a * at
    either end of a word stands for more letters there. A third column in spelling.tsv limits
    a rule to the books it names, where the old form means something else elsewhere."""
    rules = []
    for table in (HERE.parent / "wordlists" / "oldspelling.tsv", HERE / "spelling.tsv"):
        for line in table.read_text("utf-8").splitlines()[1:]:
            if not line.strip() or line.startswith("#"):
                continue
            old, new, *books = line.split("\t")
            core_old, core_new = old.strip("*"), new.strip("*")
            before = r"(?<![\wäöüß])" if not old.startswith("*") else r"(?<=[\wäöüß])"
            after = r"(?![\wäöüß])" if not old.endswith("*") else r"(?=[\wäöüß])"
            if old.startswith("*") and old.endswith("*"):
                before, after = "", ""
            only = {int(b) for b in books[0].split(",")} if books and books[0].strip() else None
            rules.append((old, re.compile(before + re.escape(core_old) + after), core_new, only))
    return rules


# Old forms a book uses for another word, so the shared table must leave them: Herzog (1919)
# already writes the gate Tor, and his Thor is the god.
KEEP = {56192: {"Thor"}}

RULES = None


def modernize(text, book=None):
    global RULES
    RULES = RULES or spelling_rules()
    for old, pattern, replacement, only in RULES:
        if (only is None or book in only) and old not in KEEP.get(book, ()):
            text = pattern.sub(replacement, text)
    return text


def clean(text, book=None):
    """A paragraph as plain text: no markup of the transcription (+spaced+, ~antiqua~, _italics_,
    illustrations, side notes, footnote marks), one space between words, today's spelling."""
    text = re.sub(r"\[(Illustration|Abbildung|Farbtafel|Sidenote|Anmerkung)[^\]]*\]", " ", text)
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"[+~_=]", "", text)
    text = text.replace("’", "'").replace("--", "–")
    return modernize(re.sub(r"\s+", " ", text).strip(), book)


def section(number, start, until, first=None):
    """A section's paragraphs (see `paragraphs`) in `pieces`, as the cards number them."""
    return [piece for p in paragraphs(number, start, until, first) for piece in pieces(p)]


def paragraphs(number, start, until, first=None):
    """The paragraphs of a book from the line that reads `start` (after its table of contents:
    the last line that reads so before `until`) up to the line that reads `until`, or the end;
    with `first`, from the paragraph that begins with it (Grimm's legends name their sources
    first)."""
    lines = [line.strip() for line in book_text(number).split("\n")]
    ends = [i for i, line in enumerate(lines) if line == until] if until else [len(lines)]
    assert ends, f"{number}: no line reads {until!r}"
    end = ends[-1]
    starts = [i for i, line in enumerate(lines[:end]) if line == start]
    assert starts, f"{number}: no line reads {start!r} before {until!r}"
    text = "\n".join(lines[starts[-1] + 1:end])
    found = [p for p in (clean(block, number) for block in re.split(r"\n\s*\n", text)) if p]
    if first:
        starts = [n for n, p in enumerate(found) if p.startswith(first)]
        assert starts, f"{number}: no paragraph of {start!r} begins {first!r}"
        found = found[starts[0]:]
    return [p for p in found if not re.fullmatch(r"[*\s]+", p)]


PIECE = 100         # words: a longer paragraph is numbered in pieces of about this size


def pieces(paragraph):
    """A long paragraph in pieces of whole sentences, so that a card can point to where its
    answer is (Grimm wrote paragraphs of 500 words). Only `read`, `check` and `review` see them."""
    sentences = re.split(r"(?<=[.!?;:«»])\s+(?=[»«]?[A-ZÄÖÜ])", paragraph)
    out, words = [""], 0
    for sentence in sentences:
        if words >= PIECE and len(paragraph.split()) > 1.5 * PIECE:
            out.append("")
            words = 0
        out[-1] = f"{out[-1]} {sentence}".strip()
        words += len(sentence.split())
    if len(out) > 1 and len(out[-1].split()) < PIECE / 3:     # no short piece at the end
        out[-2:] = [f"{out[-2]} {out[-1]}"]
    return out


def text_of(data, tab):
    """A tab's text to read in the app (its workbook tab's third column): each part's heading,
    then the paragraphs the tab covers, whole ("from" and "to" count `pieces`)."""
    covered = set(quiz.covered(data, tab))
    out, number = [], 0
    for part in tab.get("parts", [tab]):
        out.append(clean(part.get("heading", part["start"]), part["book"]))
        for paragraph in paragraphs(part["book"], part["start"], part.get("until"), part.get("first")):
            kept = []
            for piece in pieces(paragraph):
                number += 1
                if number in covered:
                    kept.append(piece)
            if kept:
                out.append(" ".join(kept))
    return out


def page(data, tab):
    """A tab's text: its parts (a tale each), their paragraphs numbered through."""
    whole = quiz.Page()
    for part in tab.get("parts", [tab]):
        found = section(part["book"], part["start"], part.get("until"), part.get("first"))
        whole.headings.setdefault(len(whole.paragraphs) + 1, []).append(clean(part.get("heading", part["start"]), part["book"]))
        whole.paragraphs += found
    return whole


quiz.page = page
quiz.text_of = text_of


# --- rank --------------------------------------------------------------------

WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")


def common_words():
    counts = Counter()
    for number in REFERENCE:
        counts.update(w.lower() for w in WORD.findall(modernize(book_text(number), number)))
    return {w for w, _ in counts.most_common(COMMON)}


def measures(text, common):
    """Words; words a sentence; LIX (words a sentence plus the per cent of words of more than six
    letters); and the per cent of words outside the common ones."""
    words = WORD.findall(text)
    sentences = max(1, len(re.findall(r"[.!?:]+(?=[\s»«\"')–-]|$)", text)))
    long = sum(len(w) > 6 for w in words)
    rare = sum(w.lower() not in common for w in words)
    return len(words), len(words) / sentences, len(words) / sentences + 100 * long / len(words), 100 * rare / len(words)


def rank(levels):
    common = common_words()
    rows = []
    for level in levels:
        data = quiz.book(level)
        for tab in data["tabs"]:
            found = page(data, tab)
            text = " ".join(found.paragraphs[n - 1] for n in quiz.covered(data, tab))
            words, length, lix, rare = measures(text, common)
            # Rare words weigh as much as LIX; length adds a point for every 1000 words.
            rows.append((lix + rare + words / 1000, level, tab["name"], words, length, lix, rare))
    print(f"{'score':>5}  {'level':6} {'tab':31} {'words':>5} {'w/sent':>6} {'LIX':>5} {'rare%':>5}")
    for score, level, name, words, length, lix, rare in sorted(rows):
        print(f"{score:5.1f}  {level:6} {name:31} {words:5} {length:6.1f} {lix:5.1f} {rare:5.1f}")


def tabs(level):
    data = quiz.book(level)
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        paragraphs = page(data, tab).paragraphs
        words = sum(len(paragraphs[n - 1].split()) for n in numbers)
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} {words} words, {len(quiz.cards(data, tab))} cards")


def lines(number, pattern):
    for n, line in enumerate(book_text(int(number)).split("\n"), 1):
        if re.search(pattern, line):
            print(f"{n:6} {line.strip()}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "rank":
        rank(sys.argv[2:] or sorted(p.parent.name for p in HERE.glob("*/book.json")))
    elif sys.argv[1] == "lines":
        lines(*sys.argv[2:4])
    elif sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])
