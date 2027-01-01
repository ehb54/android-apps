"""Quizzes on The Works of Geber in Richard Russell's English of 1678. The commands of
tools/steiner/quiz.py, for this book; the folder geber holds its book.json, which names the
workbook, the source, the chapters and the tabs. A card's "paragraphs" are numbered from 1 in
each tab.

  geber.py tabs                    the tabs, with paragraphs, words and cards
  geber.py outline <tab>           a tab's paragraphs: number, words, first words
  geber.py read    <tab> [from[-to]]   their text
  geber.py check   [tab]           format, overlaps, and answers against their paragraphs
  geber.py review  <tab> [from]    each paragraph with its cards, and which have none
  geber.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)
  geber.py odd                     the text's rare words that no word list has, to find misreadings

The text is archive.org's reading of a scan of the reprint of 1928 (J. M. Dent, London and
Toronto; E. P. Dutton, New York), fetched once into geber/cache/ (git-ignored). `build` needs only
the cards."""
import collections
import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "geber"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}

# The titles over the pages, however the scan reads them, with the page's number before or after.
HEAD = re.compile(r"\W*\w{0,4}\W*(OF THE.? ?SUM OF PERFECTION.*|.{0,12}P\w*[RE]\w*\.? MAGISTERY.*|OF .?FURNACES\W*\w*"
                  r"|OF THE INVENTION OF VERITY\W*\w*|.*INVESTIGATION OR|SEARCH OF PERFECTION.*|OR PERFECTION\W*\w*"
                  r"|\w* ?TRANSLATOR TO THE READER.*|OR VPEREEOTION.*|\d{2,3}\W?)\s*")
CHAPTER = re.compile(r"\W*[CG]HA[A-Z]?")

# How the scan reads the italic letters of the reprint, wherever they stand.
ITALICS = [
    (r"(?<!\w)[“<_/]*4r[¢#]\W?", "Art "),
    (r"(?<!\w)[“</]rt(?!\w)", "Art"),
    (r"(?<!\w)(?:A7Z|AZ|MJ|JM|AJ|JZ|/Z|AM/|A/Z|MM)(?=[aeiouy])", "M"),
    (r"(?<!\w)A/(?=[aei])", "M"),
    (r"(?<!\w)[A/M]4i?(?=x)", "Mi"),
    (r"(?<!\w)[“<_/]*4(?=[a-z/])", "A"),
    (r"(?<=\w)//(?=\w)", "ll"),
    (r"(?<=[a-zA-Z])/(?=[a-z])", "l"),
    (r"(?<=[a-z])/(?!\w)", "l"),
    (r"(?<!\w)F(?=u(?:piter|dg|nct|ice|st ))", "J"),
    (r"(?<!\w)A?rgentu", "Argentv"),
    (r"&.?c\.|€%c\.?|&¥c\.?|&F?¥?c\.", "&c."),
    (r"\bvz\.|\bv/z\.", "viz."),
]
# A chapter's first word, its letters after the first small capitals: "Tuerefore", "LEad".
OPENING = {"Bur": "But", "Ir": "It", "Aut": "All", "Arter": "After", "Pur": "Put", "Tur": "The", "Or": "Of"}

books, pages = {}, {}


def lines(data):
    path = CACHE / data["source"].rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(data["source"], headers=AGENT), timeout=90).read())
    return [line.rstrip() for line in path.read_text("utf-8").split("\n")]


def mend(text, misread):
    for wrong, right in ITALICS:
        text = re.sub(wrong, right, text)
    # Words of the misread table, whole; those with a space or a sign in them as they stand.
    text = re.sub(r"[^\W\d_]+", lambda m: misread.get(m.group(), m.group()), text)
    for wrong, right in misread.items():
        if not wrong.isalpha():
            text = text.replace(wrong, right)
    # Specks before a word, and between words.
    text = re.sub(r"(?<!\w)[‘\"“<>_/=~|©—\\@$]+(?=[A-Za-z])|(?<!\S)[‘\"“”<>_/=~|©—\\@*'-]+(?!\S)", "", text)
    return re.sub(r"\s+", " ", re.sub(r"\s+(?=[.,;:](?:\s|$))", "", text)).strip()


def opening(text):
    text = re.sub(r"^F Upiter", "Jupiter", re.sub(r"^S Aturnand", "Saturn and", text.lstrip("‘'_ ")))
    word = re.match(r"\w+", text).group()
    fixed = OPENING.get(word) or re.sub(r"^Tu(?=[eiy])", "Th", word)
    if len(fixed) > 1 and fixed[:2].isupper():
        fixed = fixed[0] + fixed[1:].lower()
    return fixed + text[len(word):]


def joined(block):
    """A block's lines as one text: a word broken at a line's end is whole again."""
    text = ""
    for line in block:
        line = line.strip()
        if text.endswith("-") and line[:1].islower():
            compound = re.search(r"(?:hundred|thousand|ten|two|three|four|five|Quick|Fire|Salt|well)-$", text)
            text = text + line if compound else text[:-1] + line
        else:
            text += (" " if text and not text.endswith("-") else "") + line
    return text


def repaired(all_lines, repairs):
    """The lines without what the scan made of the pictures: each repair names a stretch's first and
    last line, in the order of the book, and the text that stands there instead, if any."""
    at = 0
    for first, last, text in repairs:
        stripped = [line.strip() for line in all_lines]
        at = stripped.index(first, at)
        end = stripped.index(last, at)
        assert end - at < 90, f"a repair runs on: {first!r}"
        all_lines = all_lines[:at] + [text] + all_lines[end + 1:]
    return all_lines


def chapters(data):
    """Every chapter's paragraphs, by its key."""
    all_lines = repaired(lines(data), data["repairs"])
    starts, at = [], 0
    for entry in data["chapters"]:
        key, title, first = entry[:3]
        at = next((i for i in range(at + 1, len(all_lines)) if all_lines[i].startswith(first)), None)
        assert at, f"{key}: no line begins {first!r}"
        if len(entry) > 3:
            head = next(i for i in range(at, at - 40, -1) if all_lines[i].startswith(entry[3]))
        else:
            head = next(i for i in range(at, at - 25, -1) if CHAPTER.match(all_lines[i]))
        starts.append((key, head, at))
    ends = [head for _, head, _ in starts[1:]] + [next(i for i in range(at, len(all_lines)) if all_lines[i].startswith(data["end"]))]
    found = {}
    for (key, _, first), end in zip(starts, ends):
        blocks, block = [], []
        for line in all_lines[first:end] + [""]:
            if HEAD.fullmatch(line):
                continue
            if line.strip():
                block.append(line)
            elif block:
                blocks.append(block)
                block = []
        texts = []
        for block in blocks:
            text = joined(block)
            # A paragraph the page or a picture broke in two.
            if texts and (text[:1].islower() or not re.search(r"[.!?:)]\W*$", texts[-1]) or texts[-1].endswith("viz.")):
                texts[-1] = joined([texts[-1], text])
            else:
                texts.append(text)
        texts[0] = opening(texts[0])
        texts = [mend(text, data["misread"]) for text in texts]
        found[key] = [text for text in texts if re.search("[A-Za-z]{3}", text)]
    return found


def page(data, tab):
    """A tab's text: its chapters one after the other, each headed by its title."""
    if tab["id"] not in pages:
        if BOOK not in books:
            books[BOOK] = chapters(data)
        titles = {entry[0]: entry[1] for entry in data["chapters"]}
        found = pages[tab["id"]] = quiz.Page()
        for key in tab["chapters"].split():
            found.headings.setdefault(len(found.paragraphs) + 1, []).append(f"{key}. {titles[key]}")
            found.paragraphs += books[BOOK][key]
    return pages[tab["id"]]


quiz.page = page


def odd(data):
    """Words that stand once or twice in the text and in no word list, with where they stand."""
    known = {w.strip().lower() for w in open("/usr/share/dict/words")} if Path("/usr/share/dict/words").exists() else set()
    found = chapters(data)
    count = collections.Counter(w.lower() for texts in found.values() for t in texts for w in re.findall(r"[^\W\d_]+", t))
    for key, texts in found.items():
        for n, text in enumerate(texts, 1):
            for m in re.finditer(r"\S*[^\W\d_]\S*|\S+", text):
                words = re.findall(r"[^\W\d_]+", m.group())
                strange = re.search(r"[^\w\s.,;:()'’?!&-]|\d|[a-z][A-Z]", m.group())
                if strange or not words or any(
                        count[w.lower()] < 3 and w.lower() not in known and not
                        any(w.lower().endswith(e) and w.lower()[:-len(e)] in known for e in ("s", "es", "ed", "d", "eth", "th", "ing", "k"))
                        for w in words):
                    print(f"{key}¶{n}: {text[max(0, m.start() - 25):m.start()]}[[{m.group()}]]{text[m.end():m.end() + 20]}")


def tabs(data):
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        words = sum(len(page(data, tab).paragraphs[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")
    used = [key for tab in data["tabs"] for key in tab["chapters"].split()]
    left = [entry[0] for entry in data["chapters"] if entry[0] not in used]
    assert len(used) == len(set(used)), "a chapter stands in two tabs"
    if left:
        print("in no tab:", ", ".join(left))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "tabs":
        tabs(quiz.book(BOOK))
    elif command == "odd":
        odd(quiz.book(BOOK))
    elif command == "build":
        quiz.build(quiz.book(BOOK))
    else:
        quiz.main(command, BOOK, *rest)
        if command == "check":      # it has left by now if a card had an error
            print("no problems found")
