"""Quizzes on P. D. Ouspensky's Tertium Organum in its first English edition (1920). The commands
of tools/steiner/quiz.py, for this book: a folder (tertium) whose book.json names its workbook,
its source and its tabs; a card's "paragraphs" are the text's paragraphs, numbered from 1 in each
chapter, the footnotes among them.

  ouspensky.py tabs    <book>                 the tabs, with paragraphs, words and cards
  ouspensky.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  ouspensky.py read    <book> <tab> [from[-to]]   their text
  ouspensky.py check   <book> [tab]           format, overlaps, and answers against their paragraphs
  ouspensky.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  ouspensky.py build   [book ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)
  ouspensky.py mended  <book> [chapter]       the words taken from the second edition, the first's scan being unreadable
  ouspensky.py second  <book> <tab> <n>       what the second edition (1922) has where paragraph n stands

The text is archive.org's reading of a scan, fetched once into cache/ (git-ignored)."""
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
CACHE = HERE / "cache"
AGENT = {"User-Agent": "quiz-tools"}

# The line at the top of every page, however the scan reads it, with the page's number.
HEADER = re.compile(r"(\S{1,3}( \S)? (• )?)?T\w{4,7} ?O[RK]GA[NX]\s?\w{2,3}( \.)?( \S{1,3})?|\d{1,3}")
NOTE = re.compile(r"[*♦•]+ ?[\"“A-Z]|t Ibid|t Abridged")
SHORT = 60          # characters: a line of verse or the like joins the paragraph before it

# Cyrillic letters the scan reads in Latin words ("i. е.", "С. H. Hinton").
LATIN = str.maketrans("АВСЕНКМОРТХЛасеорхузткиг", "ABCEHKMOPTXAaceopxystkui")


def cached(item):
    """An archive.org text, fetched once into cache/."""
    path = CACHE / (re.sub(r"\W+", "-", item).strip("-") + ".txt")
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        request = urllib.request.Request("https://archive.org/download/" + urllib.parse.quote(item), headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    return path.read_text("utf-8")


@lru_cache(maxsize=None)
def lines_of(item):
    """A text's lines, stray Cyrillic letters written in Latin."""
    return [" ".join(line.split()) for line in cached(item).translate(LATIN).replace("\r\n", "\n").split("\n")]


@lru_cache(maxsize=None)
def words_of(item):
    """How often a text has each word."""
    return Counter(re.findall(r"[a-z]+(?:-[a-z]+)*", "\n".join(lines_of(item)).lower()))


def mend(lines, words, misread):
    """A paragraph's lines as one text. A word broken at a line's end ("affec-" "tion") is
    joined, keeping the hyphen where the text writes the word with one elsewhere."""
    parts = [lines[0]]
    for line in lines[1:]:
        found = re.search(r"([A-Za-z]+)-$", parts[-1])
        after = re.match(r"[A-Za-z]+", line)
        if found and after:
            joined = (found.group(1) + after.group(0)).lower()
            hyphened = f"{found.group(1)}-{after.group(0)}".lower()
            if words[hyphened] == 0 or words[joined] > 0:
                parts[-1] = parts[-1][:-1]
            parts.append(line)
        else:
            parts += [" ", line]
    text = "".join(parts)
    for wrong, right in misread.items():
        text = re.sub(rf"(?<!\w){re.escape(wrong)}(?!\w)", right, text)
    return text


def place(lines, heading):
    name, _, number = heading.partition("#")
    return [i for i, line in enumerate(lines) if line == name][int(number or 1) - 1]


def blocks_of(lines):
    """The text's blocks, without the pages' heads: (kind, lines), a kind being "page" (a page
    break), "note" (a footnote, up to the end of its page) or "text"."""
    blocks, block, note = [], [], False

    def finish():
        if block:
            if note and blocks and blocks[-1][0] == "note" and not NOTE.match(block[0]):
                blocks[-1][1].extend(block)
            else:
                blocks.append(("note" if note else "text", list(block)))
            block.clear()

    for i, line in enumerate(lines + [""]):
        alone = not lines[i - 1] if i else True
        if line and alone and HEADER.fullmatch(line):
            finish()
            note = False
            blocks.append(("page", []))
        elif line:
            if NOTE.match(line):
                finish()
                note = True
            block.append(line)
        else:
            finish()
    return blocks


OPEN = re.compile(r"[.!?:;)\"'”’\]…]$")


def chapter(data, plan):
    """A chapter's paragraphs: from the line that reads its "start" up to the one that reads its
    "until". "opening" is how the chapter begins, as the scan has it and as it reads (its first
    letter is a picture); what stands before it, the chapter's summary, is a heading. A footnote
    is a paragraph of its own, "[Note: ...]", put after the paragraph it interrupts."""
    lines, words = lines_of(data["source"]), words_of(data["source"])
    misread = data.get("misread", {})
    first, end = place(lines, plan["start"]) + 1, place(lines, plan["until"])
    begins, _, reads = plan["opening"].partition(" > ")
    opening = next(i for i in range(first, end) if lines[i].startswith(begins))
    found = quiz.Page()
    paragraphs = found.paragraphs
    found.headings[1] = [" ".join(line for line in lines[first:opening] if line)]
    body = [reads + lines[opening][len(begins):]] + lines[opening + 1:end]
    waiting, broken, page = [], False, False

    def rest():
        """Puts the notes that waited for the end of a paragraph after it."""
        paragraphs.extend(waiting)
        waiting.clear()

    for kind, block in blocks_of(body):
        if kind == "page":
            page = True
            continue
        text = mend(block, words, misread)
        if kind == "note":
            waiting.append(f"[Note: {text.lstrip('*♦• ')}]")
            if not broken:
                rest()
            continue
        if paragraphs and (broken or text[0].islower() and not paragraphs[-1].startswith("[Note")):
            paragraphs[-1] = mend([paragraphs[-1], text], words, misread)
        elif paragraphs and len(text) <= SHORT and not paragraphs[-1].startswith("[Note"):
            paragraphs[-1] += " / " + text
        else:
            rest()
            paragraphs.append(text)
        page = False
        broken = not OPEN.search(text)
        if not broken:
            rest()
    rest()
    return found


# --- where the scan cannot be read ----------------------------------------------------------

def dashes(text):
    return re.sub(r"\s*(—|- -)\s*", " — ", text)


def core(token):
    """A word as compared: its letters alone, in lower case."""
    return re.sub(r"[^a-z0-9]", "", token.lower())


class Second:
    """The book's second edition (1922), whose scan reads better. The first is the text used; only
    where its reading has no word does the second's word at the same place stand in."""

    def __init__(self, item, words):
        lines = [line for line in lines_of(item) if line and not re.fullmatch(r"\W*\d* ?\W*[A-Z][A-Z ’'.,\-]{6,}\W*\d*|\d+", line)]
        self.words = dashes(mend(lines, words_of(item), {}).translate(str.maketrans("“”‘’", "\"\"''"))).split()
        self.cores = [core(w) for w in self.words]
        self.known = {w for w, n in (Counter(self.cores) + Counter(words)).items() if n > 1} | {"", "a", "i"}
        self.at = defaultdict(list)
        for i in range(len(self.cores) - 2):
            self.at[tuple(self.cores[i:i + 3])].append(i)

    def signs(self, token):
        """Whether there are signs among a word's letters, so that it is no reading of anything."""
        inside = re.sub(r"[-']", "", token.strip("\"'()[].,;:!?*-—"))
        return bool(re.search(r"[^A-Za-z0-9À-ÿŒœ=+/.∞^]", inside))

    def bad(self, token):
        """Whether a word has signs in it, or is met nowhere else in either edition."""
        return self.signs(token) or core(token) not in self.known

    def beside(self, tokens):
        """The stretch of the second edition that answers to a paragraph of the first."""
        cores = [core(t) for t in tokens]
        votes = Counter()
        for i in range(len(cores) - 2):
            places = self.at.get(tuple(cores[i:i + 3]), ())
            if len(places) <= 3:
                votes.update((at - i) // 40 for at in places)
        if not votes:
            return []
        start = votes.most_common(1)[0][0] * 40
        return self.words[max(0, start - 60):start + len(tokens) + 120]

    def mend(self, text, log):
        """A paragraph with its unreadable words mended: a misread word becomes the second
        edition's when that is a known word much like it, and signs become whatever stands there."""
        tokens = text.split()
        if not any(self.bad(t) for t in tokens):
            return text
        beside = self.beside(tokens)
        found = []
        for kind, a, b, c, d in SequenceMatcher(None, [core(t) for t in tokens], [core(t) for t in beside], autojunk=False).get_opcodes():
            mine, theirs = tokens[a:b], beside[c:d]
            wrong = [t for t in mine if self.bad(t)]
            taken = False
            if kind == "replace" and wrong and 0 < a and b < len(tokens) and len(wrong) * 3 >= len(mine) and len(theirs) <= 2 * len(mine) + 4:
                like = SequenceMatcher(None, core("".join(mine)), core("".join(theirs)), autojunk=False).ratio()
                known = not any(self.bad(t) for t in theirs)
                taken = any(map(self.signs, mine)) or like >= 0.6 and known
                log.append((" ".join(mine), " ".join(theirs), taken))
            found += theirs if taken else mine
        return " ".join(found)


def table(data):
    """The table that ends the book, a paragraph for each of its cells. The scan reads across its
    columns; table.json has the pieces of each cell in order, and in brackets what the scan lost
    ("[...]" where that cannot be told)."""
    lines = lines_of(data["source"])
    blocks, block = [], []
    for line in lines[place(lines, "TABLE OF THE FOUR FORMS OF THE MANIFESTATION OF CONSCIOUSNESS") + 1:] + [""]:
        if line:
            block.append(line)
        elif block:
            blocks.append(block)
            block = []
    plan = json.loads((data["dir"] / "table.json").read_text())
    found = quiz.Page()
    for form, *cells in plan["rows"]:
        found.headings[len(found.paragraphs) + 1] = [form]
        for column, cell in zip(plan["columns"], cells):
            pieces = [line for piece in cell for line in ([piece.strip("[]") if "..." not in piece else piece]
                                                          if isinstance(piece, str) else blocks[piece])]
            text = mend(pieces, Counter(), data["table misread"])
            found.paragraphs.append(f"[Table, {form.lower()}, {column.lower()}] {text}")
    return found


chapters = {}
second = None


def chapter_of(data, name):
    """A chapter as `chapter` reads it, mended; its log says which words the second edition gave."""
    global second
    if name not in chapters:
        if name == "table":
            chapters[name] = table(data)
        else:
            if second is None:
                second = Second(data["second"], [core(w) for w in " ".join(lines_of(data["source"])).split()])
            found = chapters[name] = chapter(data, next(c for c in data["chapters"] if c["name"] == name))
            found.log = []
            found.paragraphs = [second.mend(dashes(p), found.log) for p in found.paragraphs]
    return chapters[name]


def page(data, tab):
    """A tab's text: its chapters ("II III"), their paragraphs numbered through from 1; a tab's
    "from" and "to" take a part."""
    whole = quiz.Page()
    for name in tab["chapters"].split():
        found = chapter_of(data, name)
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


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    elif sys.argv[1] == "mended":
        book = quiz.book(sys.argv[2])
        for name in [c["name"] for c in book["chapters"] if not sys.argv[3:] or c["name"] == sys.argv[3]]:
            for wrong, right, taken in chapter_of(book, name).log:
                print(f"{name}  {wrong}  {'->' if taken else 'kept, not'}  {right}")
    elif sys.argv[1] == "second":
        book = quiz.book(sys.argv[2])
        text = page(book, quiz.find(book, sys.argv[3])).paragraphs[int(sys.argv[4]) - 1]
        print(text, "\n\n1922:", " ".join(second.beside(text.split())) if second else "(the table is not compared)")
    else:
        quiz.main(*sys.argv[1:])
