"""Quizzes on The New Pearl of Great Price by Bonus of Ferrara, as Janus Lacinius printed it in
1546, in A. E. Waite's English edition (London, 1894). The commands of tools/steiner/quiz.py, for
this book; the folder pearl holds its book.json, which names the workbook, the scans, the book's
sections and the tabs. A card's "paragraphs" are numbered from 1 in each section, or through a
tab's sections if it has several.

  pearl.py tabs                      the tabs, with paragraphs, words and cards
  pearl.py outline <tab>             a tab's paragraphs: number, words, first words
  pearl.py read    <tab> [from[-to]]     their text
  pearl.py check   [tab]             format, overlaps, and answers against their paragraphs
  pearl.py review  <tab> [from]      each paragraph with its cards, and which have none
  pearl.py build                     the workbook, in apps/quiz/samples (then regenerate the catalog)
  pearl.py mended                    the words mended from the other scans, and those left doubtful
  pearl.py all                       the whole text, for choosing the sections

The text is archive.org's reading of a scan of the 1894 edition. Where the readings of two other
copies of the same edition agree against it, or only theirs is a word, theirs is taken. All are
fetched once into pearl/cache/ (git-ignored). `build` needs only the cards."""
import difflib
import hashlib
import json
import re
import sys
import urllib.request
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "pearl"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}

BREAK = "¶"         # stands between two paragraphs in a list of words
LONG = 200          # words: longer paragraphs are cut into pieces of about that size
SHORT = 28          # characters: a line shorter than that ends a paragraph (a full one has about 40)
ENDS = re.compile(r"[.!?:;)\"'”’\]]$")
ODD = re.compile(r"[\^\\|{}*_~■•<>=«»§#\"]|-$|\d[A-Za-z]|[A-Za-z]\d|[a-z][A-Z]")
# The titles over the pages, without the page number; a scan garbles them now and then.
HEADS = ["The New Pearl of Great Price", "Preface to the English Translation", "To the Gentle Reader",
         "Nuncupatory Discourse", "A Method of Perfecting Base Metals", "A Concordance of the Sages",
         "Reasons against the Art", "The Arguments of Aristotle", "Reasons in favour of the Art",
         "A General Determination", "Method of Procedure", "Chief Difficulties of Alchemy", "Unity of the Art",
         "The First Distinction", "The Second Distinction", "The Third Distinction", "The Fourth Distinction",
         "The Fifth Distinction", "This Art is noble, brief, and easy", "The Objections Refuted",
         "Philosophy of Alchemy", "The Principles of Metals", "The Generation of Metals",
         "Another Demonstration of Alchemy", "The Matter of the Stone", "Concerning Sulphur",
         "The Elements of the Stone", "Concerning the Ferment", "Theriac and Poison of the Stone",
         "Coagulum and Milk in the Stone", "Generation and Birth of the Embryo", "Analogy of Common Quicksilver",
         "Refutation of some Objections", "The Epistle of Bonus", "Extracts from Arnold de Villa Nova",
         "Epitome of Raymondus Lullius", "Extracts from Rhasis", "Extracts from Albertus Magnus, etc",
         "The Nature of the Sun and Moon"]


def core(word):
    return re.sub(r"[^a-z0-9]", "", word.lower().replace("æ", "ae").replace("œ", "oe"))


@lru_cache(None)
def scan(address):
    """A scan's lines, fetched once into cache/."""
    path = CACHE / address.rpartition("/")[2]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(address, headers=AGENT), timeout=90).read())
    return [re.sub(r"\s+", " ", line).strip() for line in path.read_text("utf-8").split("\n")]


def head(line):
    """Whether a page's first line is the title over it, with its number, or the number alone."""
    letters = re.sub(r"[^a-z]", "", line.lower())
    if len(letters) < 5:
        return len(line) < 8 and not re.search(r"[a-z]{3}", line)
    if len(line) > 60 or line.isupper() or not re.search(r"\d|[.,]$", line):
        return False
    return max(difflib.SequenceMatcher(None, letters, re.sub(r"[^a-z]", "", title.lower())).ratio()
               for title in HEADS) > 0.8


def words_of(lines, known):
    """Lines as a list of words, with BREAK between paragraphs. A page's title and a printer's mark
    at its foot go; a word broken at a line's end is joined, with its hyphen where the text has one."""
    words, blank, broken, size = [], 2, "", 0
    for line in lines:
        if not line:
            blank += 1
            continue
        if blank > 1 and head(line) or re.fullmatch(r"[A-Z0-9 ]{1,4}|[*. ]+", line):
            blank = max(blank, 2)       # what follows may go on in the middle of a sentence
            continue
        parts = line.split()
        if words and not broken and words[-1] != BREAK and not parts[0][0].islower():
            ended = ENDS.search(words[-1])
            # A paragraph ends at a blank line, or in a short line before a page's end or a heading.
            if (blank and ended or not blank and ended and size < SHORT
                    or blank == 1 and words[-1].lower() not in ("of", "the", "and", "in", "to")):
                words.append(BREAK)
        if broken:
            first = parts.pop(0)
            whole, parted = core(broken + first), f"{broken}-{re.sub(r'[^A-Za-z]', '', first)}".lower()
            words.append(broken + ("-" if known[parted] > known[whole] else "") + first)
            broken = ""
        if parts and re.search(r"[A-Za-z]-$", parts[-1]):
            broken = parts.pop()[:-1]
        words += parts
        blank, size = 0, len(line)
    return words


@lru_cache(None)
def known_words(addresses):
    """How often each word stands whole in a line of the scans."""
    return Counter(w.lower() for a in addresses for line in scan(a)
                   for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*(?![A-Za-z-])", line))


def readings(mine, theirs):
    """For each of my words, what another scan has in its place: (how many of my words it stands for,
    its words). With them, the longer stretches only one of the two has."""
    at = [i for i, w in enumerate(mine) if w != BREAK]
    theirs = [w for w in theirs if w != BREAK]
    found, apart = {}, []
    match = difflib.SequenceMatcher(None, [core(mine[i]) for i in at], [core(w) for w in theirs])
    for tag, a, b, c, d in match.get_opcodes():
        if b - a == d - c:
            found.update((i, (1, w)) for i, w in zip(at[a:b], theirs[c:d]))
        elif tag == "replace" and b - a < 4 and d - c < 4:
            found[at[a]] = (b - a, " ".join(theirs[c:d]))
        elif b - a > 2 or d - c > 2:
            apart.append(f"apart: {' '.join(mine[i] for i in at[a:b])[:300]!r} / {' '.join(theirs[c:d])[:300]!r}")
    return found, apart


def mended(source, log=None):
    """The first scan's words from the book's first line to its last, mended from the others."""
    log = [] if log is None else log
    addresses = (source["scan"], *source["others"])
    known = known_words(addresses)
    first, last = source["between"]
    lines = scan(source["scan"])
    begin = lines.index(first)
    mine = words_of(lines[begin:lines.index(last, begin) + 1], known)
    others = []
    for address in source["others"]:
        found, apart = readings(mine, words_of(scan(address), known))
        others.append(found)
        log += [f"{address.rpartition('/')[2]} {line}" for line in apart]
    votes = [[found[i] for found in others if i in found] for i in range(len(mine))]
    sure = {core(w) for w, vote in zip(mine, votes) if any(core(v) == core(w) for _, v in vote)}

    def good(text):
        return all(core(w) in sure or not core(w) for w in text.split())

    out, i = [], 0
    while i < len(mine):
        word, vote = mine[i], votes[i]
        span, right = 1, word
        agree = [v for n, v in vote if n == 1 and core(v) == core(word)]
        if word != BREAK and agree and ODD.search(word):
            right = next((v for v in agree if not ODD.search(v)), word)
        elif word != BREAK and not known[word.strip(".,;:?!()").lower()]:       # two words run together
            right = next((v for v in agree if " " in v), word)
        if word != BREAK and vote and not agree:
            (n, best), times = Counter((n, core(v)) for n, v in vote).most_common(1)[0]
            text = next(v for m, v in vote if m == n and core(v) == best)
            whole = " ".join(mine[i:i + n])
            if BREAK not in mine[i:i + n]:
                if times > 1 or good(text) and not good(whole):
                    span, right = n, text
                else:
                    log.append(f"doubtful: {whole!r} or {text!r} in: {' '.join(mine[max(0, i - 5):i + 5])}")
        elif word != BREAK and not vote and not good(word):
            log.append(f"doubtful: {word!r} in: {' '.join(mine[max(0, i - 5):i + 5])}")
        if right != " ".join(mine[i:i + span]):
            log.append(f"mended: {' '.join(mine[i:i + span])!r} -> {right!r}")
        out.append(right)
        i += span
    return out


@lru_cache(None)
def whole_book():
    """The book's paragraphs. The mended words are kept in cache/ until this file or the source changes."""
    source = json.loads((HERE / BOOK / "book.json").read_text("utf-8"))["source"]
    key = hashlib.sha256((json.dumps(source) + Path(__file__).read_text("utf-8")).encode()).hexdigest()[:12]
    path = CACHE / f"mended-{key}.json"
    if not path.exists():
        path.write_text(json.dumps(mended(source)))
    text = " ".join(json.loads(path.read_text()))
    for wrong, right in source.get("misread", {}).items():
        assert wrong in text, f"not in the text: {wrong}"
        text = text.replace(wrong, right)
    return [piece for part in text.split(BREAK) if part.strip() for piece in pieces(part.strip())]


def pieces(paragraph):
    """A long paragraph (the book has some of 800 words) in pieces of about 200 words, cut at ends of sentences."""
    count = len(paragraph.split())
    parts = max(1, round(count / LONG)) if count > LONG * 1.6 else 1
    found, words = [[]], 0
    for sentence in re.split(r"(?<=[a-z)”’][.?!]) (?=[A-Z“])", paragraph):
        if len(found) < parts and words >= count / parts * len(found):
            found.append([])
        found[-1].append(sentence)
        words += len(sentence.split())
    return [" ".join(piece) for piece in found]


def section(data, name):
    """A section's paragraphs: from the one that begins with its words up to where the next begins."""
    text = whole_book()
    starts, at = {}, 0
    for each, words in data["sections"].items():
        at = next(i for i in range(at, len(text)) if text[i].startswith(words))
        starts[each] = at
    names = list(starts)
    after = names[names.index(name) + 1:]
    return text[starts[name]:starts[after[0]] if after else len(text)]


def is_heading(text):
    """Whether a paragraph is a heading: in capitals, or short and not a line of the dialogue or a table."""
    letters = re.sub(r"[^A-Za-z]", "", text)
    if re.match(r"(Lacinius|Bonus)\.|[A-Z] = |\(", text):
        return False
    return sum(c.isupper() for c in letters) > len(letters) * 0.8 or len(text.split()) < 14


def page(data, tab):
    """A tab's text: its sections, numbered through (a tab's "from" and "to" take a part)."""
    found = quiz.Page()
    for name in tab["sections"]:
        for text in section(data, name):
            if is_heading(text):
                found.headings.setdefault(len(found.paragraphs) + 1, []).append(text)
            else:
                found.paragraphs.append(text)
    return found


quiz.page = page


def tabs():
    data = quiz.book(BOOK)
    total = [0, 0]
    for tab in data["tabs"]:
        numbers = quiz.covered(data, tab)
        text = page(data, tab).paragraphs
        words = sum(len(text[n - 1].split()) for n in numbers)
        rows = len(quiz.cards(data, tab))
        total = [total[0] + words, total[1] + rows]
        print(f"{tab['id']:3} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]} of {len(text)}, {words} words, {rows} cards")
    print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs()
    elif sys.argv[1] == "mended":
        found = []
        mended(quiz.book(BOOK)["source"], found)
        print("\n".join(found))
    elif sys.argv[1] == "all":
        for n, paragraph in enumerate(whole_book(), 1):
            print(f"[{n}] {paragraph}")
    else:
        quiz.main(sys.argv[1], BOOK, *sys.argv[2:])
