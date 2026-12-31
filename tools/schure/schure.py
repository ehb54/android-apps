"""Quizzes on Édouard Schuré's The Great Initiates (1889) in Fred Rothwell's English translation
(two volumes, first published 1913). The commands of tools/steiner/quiz.py, for this book: its
folder (initiates) has a book.json that names the workbook, the two volumes and the tabs; a card's
"paragraphs" are the text's paragraphs, numbered from 1 in each tab, the footnotes among them.

  schure.py tabs    <book>                 the tabs, with paragraphs, words and cards
  schure.py outline <book> <tab>           a tab's paragraphs: number, words, first words
  schure.py read    <book> <tab> [from[-to]]   their text
  schure.py check   <book> [tab]           format, overlaps, and answers against their paragraphs
  schure.py review  <book> <tab> [from]    each paragraph with its cards, and which have none
  schure.py build   [book ...]             the workbook, in apps/quiz/samples (then regenerate the catalog)
  schure.py chapters <book>                the chapters, with paragraphs and words

The text is archive.org's reading of two scans of each volume, fetched once into cache/ (git-ignored)
and read against each other: where one stumbles, the other's word is taken."""
import hashlib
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

# What stands over the pages, with the page's number before or after it.
RUNNING = """RAMA; KRISHNA; HERMES; MOSES; ORPHEUS; PYTHAGORAS; PLATO; JESUS, THE LAST GREAT INITIATE; PREFACE;
INTRODUCTION; INTRODUCTION TO; ESOTERIC TEACHING; HUMAN RACES AND RELIGION; THE MISSION OF RAMA;
THE EXODUS AND THE CONQUEST; THE GREAT ANCESTOR; THE VEDIC RELIGION; HEROIC INDIA; THE KING OF MATHURA;
THE VIRGIN DEVAKI; KRISHNA’S YOUTH; INITIATION; THE DOCTRINE OF THE INITIATES; TRIUMPH AND DEATH;
RADIANCE OF THE SOLAR WORD; THE SPHINX; ISIS; THE INITIATION; THE TESTS; OSIRIS. DEATH AND RESURRECTION;
THE VISION OF HERMES; THE MONOTHEISTIC TRADITION; INITIATION OF MOSES IN EGYPT; THE SEPHER BERESHIT;
THE VISION OF SINAI; THE EXODUS; THE WILDERNESS; MAGIC AND THEURGY; THE DEATH OF MOSES; PREHISTORIC GREECE;
THE TEMPLE OF JUPITER; DIONYSIAC FETE; EVOCATION; THE DEATH OF ORPHEUS; GREECE IN THE SIXTH CENTURY;
YEARS OF TRAVEL; THE TEMPLE OF DELPHI; THE ORDER AND THE DOCTRINE; MARRIAGE OF PYTHAGORAS;
REVOLUTION AT CROTON; THE MASTER'S END; THE SCHOOL AND ITS DESTINY; PLATO AND SOCRATES; THE INITIATION OF PLATO;
THE MYSTERIES OF ELEUSIS; THE WORLD AT BIRTH OF JESUS; FIRST DEVELOPMENT OF JESUS; THE ESSENES;
THE PUBLIC LIFE OF JESUS; ESOTERIC INSTRUCTION; MIRACLES; APOSTLES; WOMEN; STRUGGLE WITH THE PHARISEES;
FLIGHT TO CAESAREA; FLIGHT TO CASAREA; THE TRANSFIGURATION; FINAL JOURNEY TO JERUSALEM; THE PROMISE; THE SUPPER;
TRIAL OF JESUS; DEATH AND RESURRECTION; THE PROMISE AND ITS FULFILMENT; THE TEMPLE"""
RUNNING = {re.sub(r"[^A-Z]", "", title) for title in re.split(r";\s+", RUNNING)}

NOTE = re.compile(r"[1-4i*†}|] ?[“‘\"']{0,2} ?[A-Z]")    # how a footnote begins
NOTE_LINE = 57      # characters: a footnote's lines, in smaller type, are longer than the body's
ENDED = re.compile(r"[.!?:;][)\"'”’\]*\d ]*$|[”’)]$")   # how a paragraph ends

LONG = 300          # words: a longer paragraph is cut at a sentence's end, into parts of about 200
SENTENCE = re.compile(r"(?<=[a-zé]{3}[.!?])([”’\"]?) (?=[“‘\"]?[A-Z])")
SPECKS = {"ticenprosnontenmsmntess:", "ESR ney eS PSST", "4 FT acini", "ARES", "ME SRS FE RES", "savage tale cbt ie",
          "flashes of PT ae", "pioUe, FHE LAS! GREAT", "INITIATE", "THE LAST GREAT INITIATE"}

# What both scans misread, above all æ, œ and italics. Greek in the footnotes stays unreadable.
MISREAD = {re.compile(rf"(?<![A-Za-zÀ-ÿ])(?:{wrong})(?![A-Za-zÀ-ÿ])"): right for wrong, right in {
    r"C(?:ze|z)sar(ea|s|ism)?": r"Cæsar\1", r"C[eæ]?asarea|Cesarea|C[AÆ]SAREA": "Cæsarea", r"Cesar(s|ism)?": r"Cæsar\1",
    r"Chaldze?a(n|ns|ic)?": r"Chaldæa\1", r"Jud(?:ze?|ee)a": "Judæa", r"Aramze?an": "Aramæan", r"Maccab(?:z|ee|e)us": "Maccabæus",
    r"Phocze?ans": "Phocæans", r"Ph(?:c|e)enician(s)?": r"Phœnician\1", r"Z?Edipus|Zdipus": "Œdipus", r"ZEneas": "Æneas",
    r"ZEneid": "Æneid", r"zsthetic": "æsthetic", r"pzean": "pæan", r"LEternal|Zternal": "Eternal", r"[EZ]schylus|Aschylus": "Æschylus",
    r"olian": "Æolian", r"Zhe": "The", r"Zzov|Lzon": "Lion", r"Bz": "Bull", r"J[tT] (?=[a-z])": "It ", r"T[ft](?= [a-z])": "It",
    r"tne|tke|¢he": "the", r"Tbrim": "Ibrim", r"[rv](?:é|d)le(s)?": r"rôle\1", r"f[ée](?:te|fe)(s|d)?": r"fête\1", r"(?:é|d[’']?é)(?:tr|ir)e": "être",
    r"dkasha": "akasha", r"Argonautzcs": "Argonautics", r"Vezl": "Veil", r"uszversal": "universal", r"[JTl]saiah": "Isaiah",
    r"lamblichus": "Iamblichus", r"lacchos|Tacchos": "Iacchos", r"xatura": "natura", r"Ziirich": "Zürich", r"mustat": "mustai",
    r"ze(?=\.)": "i.e", r"Iam": "I am", r"[TJ](?= (?:am|die|will|have|see|saw|feel|shall|know|knew|tell|do|was|hear|swear|say|love|cannot)\b)": "I",
    r"Gereszs": "Genesis", r"purohtta": "purohita", r"MahAdeva": "Mahadeva", r"RamayAna": "Ramayana", r"dezng": "being",
    r"injinitum": "infinitum", r"vazson": "raison", r"Jnscription": "Inscription", r"Timeus": "Timæus", r"argyropcea": "argyropœia",
    r"chrysopcea": "chrysopœia", r"Philoscphers": "Philosophers", r"[Ss]phynx": "Sphinx", r"Tenarus": "Tænarus",
    r"dvolution": "involution", r"Aom": "hom", r"gersea": "persea", r"@être": "d’être",
    # A page's last line that the scan has at the foot of the page before.
    r"\* breadth and universality, embraces both sides of \| formulating": "formulating",
    r"Jesus, in his life\. In the Lord": "Jesus, in his breadth and universality, embraces both sides of life. In the Lord",
}.items()}


def cached(item):
    """An archive.org text, fetched once into cache/."""
    path = CACHE / (re.sub(r"\W+", "-", item).strip("-") + ".txt")
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        request = urllib.request.Request("https://archive.org/download/" + urllib.parse.quote(item), headers=AGENT)
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    return path.read_text("utf-8")


def lines_of(item):
    return [re.sub(r"\s+", " ", line).strip() for line in cached(item).replace("\r\n", "\n").split("\n")]


def letters(text):
    return re.sub(r"[^a-zà-ÿ]", "", text.lower())


def tokens(line):
    return line.split(" ") if line else []


class Collation:
    """Two scans of one printing (the same lines on the same pages), read against each other: a line
    of the first is mended from the second where the second reads better. A word is known when both
    scans have it somewhere, or one has it three times: a misreading is seldom made twice alike."""

    def __init__(self, first, second):
        self.first, self.second = lines_of(first), [line for line in lines_of(second) if line]
        one, two = (Counter(w for line in lines for w in map(letters, re.split(r"[ \u2014-]", line)) if w)
                    for lines in (self.first, self.second))
        self.known = {w for w in one if two[w] or one[w] > 2} | {w for w in two if two[w] > 2}
        self.known -= set("bcdefghjklmnpqrstuvwxyz")

    def bad(self, words):
        """How much of a reading is no word: unknown words, and signs that stand for none."""
        return sum(1 for token in words for part in re.split(r"[\u2014-]", token)
                   if (letters(part) and letters(part) not in self.known) or (part and not re.search(r"\w", part)
                                                                             and not re.fullmatch(r"[.:;!?“”‘’\"'—]+", part))
                   or re.search(r"[|~_\\<>{}^=©«]", part) or re.search(r"[a-z][A-Z0-9]|\d[a-z]", part))

    def line(self, one, two):
        """One line in the better reading of each word."""
        if one == two or running(one) or re.match(r"CHAPTER|JESUS$", one):
            return one
        a, b = tokens(one), tokens(two)
        out = []
        for kind, i, k, m, n in SequenceMatcher(None, [letters(t) or t for t in a], [letters(t) or t for t in b], False).get_opcodes():
            if kind == "equal":
                for x, y, after in zip(a[i:k], b[m:n], (a + [""])[i + 1:k + 1]):
                    # The first scans read many a full stop as a comma.
                    out.append(x[:-1] + "." if x[-1:] == "," and y[-1:] == "." and re.match(r"\W*[A-Z]|$", after) else x)
            elif self.bad(b[m:n]) < self.bad(a[i:k]):
                out += b[m:n]
            else:
                out += a[i:k]
        return " ".join(out)

    def lines(self):
        """The first scan's lines, blank ones among them, mended."""
        places = [i for i, line in enumerate(self.first) if line]
        a, b = [self.first[i] for i in places], self.second
        out = list(self.first)
        for kind, i, k, m, n in SequenceMatcher(None, [letters(t) for t in a], [letters(t) for t in b], False).get_opcodes():
            if kind == "equal":
                pairs = [(x, x - i + m) for x in range(i, k)]
            elif kind == "replace" and (k - i) * (n - m) <= 40000:
                pairs = self.pairs(a, b, i, k, m, n)
            else:
                continue
            for x, y in pairs:
                out[places[x]] = self.line(a[x], b[y])
            # Lines without a partner on both sides, between two pairs: the better reading of them all.
            for (x, y), (p, q) in zip([(i - 1, m - 1)] + pairs, pairs + [(k, n)]):
                mine, other = a[x + 1:p], [line for line in b[y + 1:q] if not running(line)]
                if not mine and len(other) > 2 and x >= i:      # lines the first scan has lost
                    out[places[x]] += "\n" + "\n".join(other)
                elif mine and other and not any(running(line) or line == "JESUS" for line in mine) and self.bad(tokens(" ".join(other))) < self.bad(tokens(" ".join(mine))):
                    for at in range(x + 1, p):
                        out[places[at]] = None
                    out[places[x + 1]] = "\n".join(other)
        return "\n".join(line for line in out if line is not None).split("\n")

    def pairs(self, a, b, i, k, m, n):
        """The lines that are the same line in two readings, in order (the most alike in sum)."""
        like = {}
        for x in range(i, k):
            for y in range(m, n):
                ratio = SequenceMatcher(None, letters(a[x]), letters(b[y]), False).ratio()
                like[x, y] = ratio if ratio > 0.55 else 0
        best = {}
        for x in range(k, i - 1, -1):
            for y in range(n, m - 1, -1):
                best[x, y] = 0 if x == k or y == n else max(
                    best[x + 1, y], best[x, y + 1], best[x + 1, y + 1] + like[x, y])
        found, x, y = [], i, m
        while x < k and y < n:
            if like[x, y] and best[x, y] == best[x + 1, y + 1] + like[x, y]:
                found.append((x, y))
                x, y = x + 1, y + 1
            elif best[x, y] == best[x + 1, y]:
                x += 1
            else:
                y += 1
        return found


volumes = {}


def volume_lines(volume):
    """A volume's lines, its two scans collated (kept in cache/, for as long as this file is the same)."""
    if volume["item"] not in volumes:
        stamp = hashlib.sha256(Path(__file__).read_bytes() + json.dumps(volume).encode()).hexdigest()[:16]
        path = CACHE / f"collated-{stamp}.txt"
        if not path.exists():
            text = "\n".join(Collation(volume["item"], volume["second"]).lines())
            path.write_text(text, "utf-8")
        volumes[volume["item"]] = path.read_text("utf-8").split("\n")
    return volumes[volume["item"]]


def capitals(line):
    return bool(re.search(r"[A-Z]{3}", line)) and line == line.upper()


def running(line):
    """Whether a line is a page's head: a title of RUNNING with, or without, the page's number."""
    for part in (line, re.sub(r"^\S{1,7} |^\S \S{1,3} ", "", line), re.sub(r" ?[^A-Z]?( \S)? \S{1,6}$", "", line)):
        if re.sub(r"[^A-Z]", "", part) in RUNNING and part == part.upper():
            return True
    return False


def noise(block):
    """Whether a block is a page's number, a sheet's mark or a speck on the paper."""
    text = " ".join(block)
    return len(text) <= 3 or not re.search(r"[A-Za-z]{3}", text) or all(line in SPECKS for line in block)


def mend(lines, words):
    """A paragraph's lines as one text. A word broken at a line's end ("affec-" "tion") is
    joined, keeping the hyphen where the text writes the word with one elsewhere."""
    text = lines[0]
    for line in lines[1:]:
        found = re.search(r"([A-Za-zÀ-ÿ]+)-$", text)
        after = re.match(r"[A-Za-zÀ-ÿ]+", line)
        if found and after:
            joined = (found.group(1) + after.group(0)).lower()
            hyphened = f"{found.group(1)}-{after.group(0)}".lower()
            text = text + line if words[hyphened] > 0 and words[joined] == 0 else text[:-1] + line
        else:
            text += " " + line
    text = re.sub(r" ([;:?!])", r"\1", text)
    for wrong, right in MISREAD.items():
        text = wrong.sub(right, text)
    return text


def indented(block):
    """A block of the body's lines as its paragraphs: the scan drops the indent of a new one, but
    the line before it is mostly a short one that ends a sentence."""
    parts = [[]]
    for line, after in zip(block, block[1:] + [""]):
        parts[-1].append(line)
        if after and len(line) <= 40 and ENDED.search(line) and re.match(r"[“‘\"']*[A-Z]", after):
            parts.append([])
    return parts


def cut(text):
    """A long paragraph in parts of about 200 words, whole sentences each."""
    size = len(text.split())
    if size <= LONG or text.startswith("[Note"):
        return [text]
    sentences = SENTENCE.sub(r"\1\n", text).split("\n")
    parts, wanted = [""], size / round(size / 200)
    for sentence in sentences:
        if len(parts[-1].split()) + len(sentence.split()) / 2 > wanted and parts[-1]:
            parts.append("")
        parts[-1] = (parts[-1] + " " + sentence).strip()
    if len(parts) > 1 and len(parts[-1].split()) < 50:
        parts[-2:] = [parts[-2] + " " + parts[-1]]
    return parts


def blocks_of(lines):
    """The text's blocks of lines without the pages' heads and numbers: (kind, lines), a kind being
    "page" (a page break), "title" (capitals), "note" (a footnote) or "text"."""
    pages, block = [[]], []
    for line in lines + [""]:
        if line:
            block.append(line)
            continue
        if len(block) == 1 and running(block[0]):
            pages.append([])
        elif block and not noise(block):
            if len(block) > 1 and re.fullmatch(r"\d{1,3}|[IVX]+\. \w", block[-1]):
                block.pop()             # a page's number, or a sheet's, under its last line
            pages[-1].append(block)
        block = []
    found, unfinished = [], False       # a footnote may go on at the foot of the next page
    for page in pages:
        note = False
        kinds = []
        for i, block in enumerate(page):
            small = max(map(len, block)) >= NOTE_LINE
            last = all(max(map(len, other)) >= NOTE_LINE or NOTE.match(other[0]) or len(other) == 1 for other in page[i:])
            if not note and last and (NOTE.match(block[0]) or (unfinished and small)):
                note = True
            kinds.append("note" if note else "title" if all(capitals(one) for one in block) else "text")
        found += zip(kinds, page)
        found.append(("page", []))
        notes = [block for kind, block in zip(kinds, page) if kind == "note"]
        unfinished = bool(notes) and not ENDED.search(notes[-1][-1])
    return found


def place(lines, heading):
    name, _, number = heading.partition("#")
    return [i for i, line in enumerate(lines) if line == name][int(number or 1) - 1]


def chapters(data):
    """Every chapter as (its volume's lines, first line, end line): a volume's first line, the
    lines where its books begin (their title pages and prefaces go with their first chapter), and
    its lines "CHAPTER II". Chapter 0 is what stands before the first book."""
    found = []
    for volume in data["source"]:
        lines = volume_lines(volume)
        books = [place(lines, book) for book in volume["books"]]
        starts = sorted(books + [i for i, line in enumerate(lines) if re.match(r"CHAPTER [IVXHl]", line)])
        if "front" in volume:           # what comes before the first book: a chapter of its own
            starts.insert(0, place(lines, volume["front"]))
        # A book's first chapter begins with the book.
        starts = [i for n, i in enumerate(starts) if not (n and starts[n - 1] in books)]
        end = place(lines, volume["end"])
        for start, until in zip(starts, starts[1:] + [end]):
            found.append((lines, start, until))
    assert len(found) == data["chapters"], f"{len(found)} chapters"
    return found


def chapter(lines, start, until):
    """A chapter's paragraphs and headings. A footnote is one paragraph, "[Note: ...]", after the
    paragraph that the page's end interrupts."""
    words = Counter(w.lower() for line in lines for w in re.findall(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*", line))
    items = []                  # [kind, text]: headings, paragraphs and notes in their order
    last, note = None, None     # the last paragraph (None after a heading) and the last note, as items
    for kind, block in blocks_of(lines[start:until]):
        if kind == "page":
            continue
        if re.match(r"CHAPTER [IVXHl]", block[0]):
            if len(block) > 1:
                items.append(["title", mend(block[1:], words)])
            last = None
        elif kind == "note":
            text = mend(block, words)
            if note and not ENDED.search(note[1]) and not NOTE.match(text):
                note[1] = mend([note[1], text], words)
            else:
                note = ["note", text]
                items.append(note)
        elif kind == "title" and re.search(r"\.\W?$", mend(block, words)) and last:
            last[1] += " / " + mend(block, words)       # a name in capitals on a line of its own
        elif kind == "title" or capitals(block[0]) and len(" ".join(block)) <= 110 or not last and len(" ".join(block)) <= 60 and not ENDED.search(block[-1]):
            items.append(["title", mend(block, words)])
            last = None
        else:
            for part in indented(block):
                text = mend(part, words)
                if last and (not ENDED.search(last[1]) or text[0].islower()):
                    last[1] = mend([last[1], text], words)
                elif last and len(text) <= 60 and not re.match(r"[“‘]", text):
                    last[1] += " / " + text             # a line of verse or a short line
                else:
                    last = ["text", text]
                    items.append(last)
    found = quiz.Page()
    for kind, text in items:
        if kind == "title":
            found.headings.setdefault(len(found.paragraphs) + 1, []).append(text)
        elif kind == "note":
            found.paragraphs.append(f"[Note: {text}]")
        else:
            found.paragraphs += cut(text)
    return found


pages = {}


def page(data, tab):
    """A tab's text: its chapter or chapters, numbered through from 1 (its "from" and "to" take a part)."""
    whole = quiz.Page()
    numbers = tab["chapter"] if isinstance(tab["chapter"], list) else [tab["chapter"]]
    for number in numbers:
        if number not in pages:
            pages[number] = chapter(*chapters(data)[number])
        found = pages[number]
        for n, headings in found.headings.items():
            whole.headings.setdefault(len(whole.paragraphs) + n, []).extend(headings)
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
    elif sys.argv[1] == "chapters":
        for number, where in enumerate(chapters(quiz.book(sys.argv[2]))):
            found = chapter(*where)
            print(number, where[1] + 1, len(found.paragraphs), "paragraphs,",
                  sum(len(text.split()) for text in found.paragraphs), "words:", found.headings)
    else:
        quiz.main(*sys.argv[1:])
