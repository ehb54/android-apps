"""Quizzes on Max Heindel's The Rosicrucian Cosmo-Conception, from its first edition (1909).
The commands of tools/steiner/quiz.py, for this book, a folder (cosmo) whose book.json names
its workbook, its source and its tabs; a card's "paragraphs" are the text's paragraphs,
numbered from 1 in each chapter.

  heindel.py tabs    <book>                 the tabs, with paragraphs, words and cards
  heindel.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  heindel.py read    <book> <tab> [from[-to]]   their text
  heindel.py check   <book> [tab]           format, overlaps, and answers against their paragraphs
  heindel.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  heindel.py build   [book ...]             the workbook, in apps/quiz/samples (then regenerate the catalog)
  heindel.py mended  <book>                 the words mended from the other printings, and those left doubtful

The text is archive.org's reading of a scan of the first edition. Where the scan misread a
word, the word comes from scans of the second and third editions (1910, 1911), at the same
place. All are fetched once into cache/ (git-ignored)."""
import difflib
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"
AGENT = {"User-Agent": "quiz-tools"}

PAGE = "\f"         # stands between two pages
ENDS = re.compile(r"[.!?:;)\"'”’\]]$")
STRANGE = re.compile(r"[\^\\|{}*_~■•<>=«»§]|\d[A-Za-z]|[A-Za-z]\d|[a-z][A-Z]")
SMALL = ("with", "from", "between", "into")


def cached(item):
    """An archive.org text, fetched once into cache/."""
    path = CACHE / f"{item}-djvu.txt"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        address = f"https://archive.org/download/{item}/{urllib.parse.quote(item)}_djvu.txt"
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(address, headers=AGENT), timeout=90).read())
    return path.read_text("utf-8")


@lru_cache(None)
def lines_of(item):
    return [re.sub(r"\s+", " ", line).strip() for line in cached(item).split("\n")]


def between(item, before, after):
    """The numbers of the lines between two lines of a scan, given by their text."""
    lines = lines_of(item)
    first = lines.index(before)
    return first + 1, lines.index(after, first)


def source_lines(source):
    """The first edition's lines: a chart ("gaps") cut out, as if a page ended there, and a page
    the scan spoiled ("patches") put in from another printing."""
    lines = list(lines_of(source["item"]))
    edits = [(*between(source["item"], *gap), ["", "", ""]) for gap in source["gaps"]]
    for patch in source["patches"]:
        first, end = between(patch["item"], *patch["between"])
        edits.append((*between(source["item"], *patch["for"]), lines_of(patch["item"])[first:end]))
    for first, end, instead in sorted(edits, reverse=True):
        lines[first:end] = instead
    return lines


def core(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def head(line):
    """Whether a page's first line is its running head: capitals, or what the scan made of them."""
    letters = re.sub(r"[^A-Za-z]", "", line)
    return len(line) < 70 and len(letters) > 5 and sum(c.isupper() for c in letters) >= len(letters) * 0.7


def blocks_of(lines):
    """The text's blocks, each a list of lines, with PAGE at each page break: two blank lines or
    more, and mostly a running head, left out like the number at a page's foot."""
    blocks, block, blank = [], [], 0
    for line in lines + [""]:
        if line:
            if not block and blank > 1:
                blocks.append(PAGE)
                if head(line) and not re.match(r"CHAPTE|PART", line):
                    blank = 0
                    continue
            blank = 0
            block.append(line)
            continue
        if block and not (len(block) == 1 and re.fullmatch(r"[\dilIOoS^ ]{1,4}", block[0])):
            blocks.append(block)
        block = []
        blank += 1
    return blocks


def join(lines, known):
    """Lines as one text. A word broken at a line's end ("affec-" "tion") is joined, keeping the
    hyphen where the text writes the word with one more often than without."""
    parts = [lines[0]]
    for line in lines[1:]:
        found = re.search(r"([A-Za-z]+)-$", parts[-1])
        after = re.match(r"[A-Za-z]+", line)
        if found and after:
            joined = (found.group(1) + after.group(0)).lower()
            hyphened = f"{found.group(1)}-{after.group(0)}".lower()
            if known[hyphened] <= known[joined]:
                parts[-1] = parts[-1][:-1]
            parts.append(line)
        else:
            parts.append(" " + line)
    return "".join(parts)


@lru_cache(None)
def words_known(items):
    """How often each word, with its hyphens, stands whole in a line."""
    return Counter(w.lower() for item in items for line in lines_of(item)
                   for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*(?![A-Za-z-])", line))


class Printings:
    """The other printings, to mend a scan's misreadings from: how many of them have a word, and
    what each has between the same neighbors."""

    def __init__(self, items):
        self.known = words_known(items)
        self.having = Counter()
        self.threes = Counter()
        self.places = defaultdict(list)
        for item in items:
            blocks = [block for block in blocks_of(lines_of(item)) if block != PAGE]
            words = capital(join([line for block in blocks for line in block], self.known), self.known).split()
            cores = [core(word) for word in words]
            self.having.update(set(cores))
            self.threes.update(set(zip(cores, cores[1:], cores[2:])))
            for a, b, word, c, d in zip(cores, cores[1:], words[2:], cores[3:], cores[4:]):
                for key in ((a, b, c, d), (a, b, c, None), (None, b, c, d), (a, b, None, None), (None, None, c, d)):
                    self.places[key].append(word)

    def readings(self, a, b, c, d):
        """How often the others have each word where one stands between these, and how surely it
        is the same place: by the two words on both sides (3), by three of them (2), by two (1)."""
        for sure, keys in ((3, ((a, b, c, d),)), (2, ((a, b, c, None), (None, b, c, d))),
                           (1, ((a, b, None, None), (None, None, c, d)))):
            near = max((self.places.get(key, ()) for key in keys if "" not in key), key=len, default=())
            if near:
                return Counter(near), sure
        return Counter(), 0


def like(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def capital(text, known):
    """A text whose capital R the scan reads as E ("Eegion")."""
    return re.sub(r"\bE([a-z]{2,})", lambda m: "R" + m[1] if known["r" + m[1]] > known["e" + m[1]] / 2 and m[1] != "ast"
                  else m[0], text)


def mend(text, printings, log=None):
    """A text with the scan's misreadings mended. A word that no two other printings have, or
    with strange signs in it, gives way to a like one that two of them have at its place; any
    other word only to one much like it that three have there, if at most one has the scan's."""
    words = capital(text, printings.known).split()
    cores = ["", ""] + [core(word) for word in words] + ["", ""]
    out = []
    for i, word in enumerate(words):
        a, b, mine, c, d = cores[i:i + 5]
        strange = STRANGE.search(word)
        if not mine or printings.threes[b, mine, c] > 1 and not strange:
            out.append(word)
            continue
        odd = strange or printings.having[mine] < 2
        found, sure = printings.readings(a, b, c, d)
        agree = sum(n for w, n in found.items() if core(w) == mine)
        digits = any(ch.isdigit() for ch in word)
        need = 0.8 if sure < 2 or digits else 0.5 if strange else 0.65
        ratio, times, right = max(((like(word, w), n, w) for w, n in found.items()
                                   if n > 1 and printings.having[core(w)] > 1 and not STRANGE.search(w)), default=(0, 0, word))
        good = ratio >= need and right != word and (odd or sure > 2 and times > 2 and agree < 2 and core(right) != mine
                                                    and not digits and printings.known[core(right)] > 3)
        if log is not None and (good or odd):
            log.append((word, right if good else None, bool(odd), " ".join(words[max(0, i - 4):i + 4])))
        out.append(right if good else re.sub(r"[\^■•*~|_\\]+", "", word) or word)
    return " ".join(out)


@lru_cache(None)
def printings_of(items):
    return Printings(items)


def junk(block):
    """Whether a block is what the scan made of a drawing: mostly no words."""
    words = [word for word in " ".join(block).split() if word != "—"]
    plain = [w for w in words if re.fullmatch(r"\W*([A-Z]?[a-z]+([-’'][A-Za-z]+)*|[A-Z]+|\d+)\W*", w)]
    return len([w for w in plain if len(core(w)) > 1 or w in "aIO"]) < len(words) * 0.45


def title(text):
    """Whether a line is a heading: short, with a full stop, and every longer word has a capital."""
    return (len(text) < 60 and re.fullmatch(r"[A-Z].*[A-Za-z\"^][.?]?", text) and re.search(r"[.?]$", text)
            and all(w[0].isupper() or w in SMALL for w in re.findall(r"[A-Za-z]{4,}", text)))


def chapter(source, start, until, log=None):
    """A chapter's paragraphs and headings, from the line that reads `start` up to the one that
    reads `until`. A short line, of verse or a list, joins the paragraph before it."""
    lines = source_lines(source)
    first = lines.index(start)
    known = words_known((source["item"], *source["others"]))
    printings = printings_of(tuple(source["others"]))
    found = quiz.Page()
    raw, broken = [], False
    blocks = blocks_of(lines[first + 1:lines.index(until, first)])
    for at, block in enumerate(blocks):
        if block == PAGE:
            broken = broken or bool(raw) and not ENDS.search(raw[-1][-1])
            continue
        text = " ".join(block)
        cut = blocks[at + 1:at + 2] == [PAGE] and not ENDS.search(text)      # a page ends in it
        if broken or (raw and text[0].islower()):
            raw[-1] += block
        elif junk(block):
            continue
        elif title(text) and not (raw and re.search(r"\b(the|of|and)$", raw[-1][-1])):
            found.headings.setdefault(len(raw) + 1, []).append(mend(text, printings, log))
        elif raw and len(text) <= 60 and not cut:
            raw[-1].append("/ " + text)
        else:
            raw.append(list(block))
        broken = False
    found.paragraphs = [mend(join(block, known), printings, log) for block in raw]
    return found


chapters = {}


def text_of(source, name, ends):
    """A chapter, kept in cache/ until this file or its source changes: mending takes seconds."""
    if name not in chapters:
        key = json.dumps([source, ends]) + Path(__file__).read_text("utf-8")
        path = CACHE / f"chapter-{name}-{hashlib.sha256(key.encode()).hexdigest()[:12]}.json"
        if not path.exists():
            found = chapter(source, *ends)
            path.write_text(json.dumps([found.paragraphs, found.headings]))
        found = quiz.Page()
        found.paragraphs, headings = json.loads(path.read_text())
        found.headings = {int(n): lines for n, lines in headings.items()}
        chapters[name] = found
    return chapters[name]


def page(data, tab):
    """A tab's text: its chapter, numbered from 1 (a tab's "from" and "to" take a part). Short
    chapters may share a tab ("5 6 7"); their paragraphs are then numbered through."""
    whole = quiz.Page()
    for name in tab["chapter"].split():
        found = text_of(data["source"], name, data["chapters"][name])
        for n, headings in found.headings.items():
            whole.headings[len(whole.paragraphs) + n] = headings
        whole.paragraphs += found.paragraphs
    return whole


quiz.page = page


def tabs(name):
    data = quiz.book(name)
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        paragraphs = page(data, tab).paragraphs
        words = sum(len(paragraphs[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} of {len(paragraphs)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


def mended(name):
    data = quiz.book(name)
    for number, ends in data["chapters"].items():
        log = []
        chapter(data["source"], *ends, log)
        print(f"== {number}: {sum(1 for entry in log if entry[1])} mended, {sum(1 for entry in log if not entry[1])} doubtful")
        for word, right, odd, around in log:
            print(f"  {word} {'->' if odd else '=>'} {right}  in: {around}" if right else f"  {word} ? in: {around}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    elif sys.argv[1] == "mended":
        mended(sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])
