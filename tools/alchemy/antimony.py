"""Quizzes on Basil Valentine's The Triumphal Chariot of Antimony, with the commentary of Theodore
Kerckringius. The commands of tools/steiner/quiz.py, for this book; the folder antimony holds its
book.json, which names the workbook, the source and the tabs. A card's "paragraphs" are
the paragraphs of the whole book, numbered through.

  antimony.py tabs                    the tabs, with paragraphs, words and cards
  antimony.py outline [tab]           paragraphs: number, words, first words (all without a tab)
  antimony.py read    <tab> [from[-to]]   their text
  antimony.py check   [tab]           format, overlaps, and answers against their paragraphs
  antimony.py review  <tab> [from]    each paragraph with its cards, and which have none
  antimony.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)
  antimony.py differ                  where the scan's reading and another copy's differ

The text is archive.org's reading of a scan of A. E. Waite's edition (London: James Elliott and
Co., 1893), fetched once into antimony/cache/ (git-ignored). A paragraph that begins
"[Kerckringius]" is a footnote of the commentary, after the paragraph it belongs to; one that
begins "[Waite]" is a note of the editor's. `build` needs only the cards.

The reader (class Scan) also serves turba.py, whose book is printed the same way."""
import difflib
import json
import re
import statistics
import sys
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
AGENT = {"User-Agent": "quiz-tools"}
# The mark a footnote begins with: * † ‡ § ‖, as the scan reads them.
MARK = re.compile(r"[*†‡§‖•^](?! ?[a-z])|\|[|l]? ?(?=[A-Z][a-z]|\")|[tfJI+\\{}] ?(?=[A-Z][a-z]|\")")


class Scan:
    """A book as archive.org reads its scan: pages with a line over them, paragraphs with a
    blank line between them, and footnotes in smaller type, so in longer lines, at the foot."""

    def __init__(self, name, header, noter, longest):
        self.name = name            # its folder
        self.header = header        # the pattern of the line over a page
        self.noter = noter          # whose a footnote is, by the number of its page
        self.longest = longest      # the letters of a line of the text: a footnote's are longer
        self.data = json.loads((HERE / name / "book.json").read_text("utf-8"))
        self.found = {}

    def raw(self, item):
        path = HERE / self.name / "cache" / f"{item}_djvu.txt"
        if not path.exists():
            path.parent.mkdir(exist_ok=True)
            request = urllib.request.Request(f"https://archive.org/download/{item}/{item}_djvu.txt", headers=AGENT)
            path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
        return path.read_text("utf-8")

    def lines(self, item, mend):
        text = "\n".join(re.sub(r"\s+", " ", line).strip() for line in self.raw(item).replace("\r\n", "\n").split("\n"))
        for wrong, right in self.data["misread"].items() if mend else ():
            if wrong not in text:
                print("not in the text:", repr(wrong), file=sys.stderr)
            text = text.replace(wrong, right)
        found = text.split("\n")
        first = found.index(self.data["start"])
        return found[first:next(i for i in range(first, len(found)) if found[i] == self.data["until"])]

    def pages(self, item, mend):
        """The pages, each a list of blocks (lists of lines) without the line over the page."""
        pages, block = [[]], []
        for line in self.lines(item, mend) + [""]:
            over = self.header.fullmatch(line)
            if line and self.heading([line]):       # a title right over its text
                if len("".join(block)) > 3:
                    pages[-1].append(block)
                if line == line.upper() and pages[-1]:      # a page that opens a part has no line over it
                    pages.append([])
                pages[-1].append([line])
                block = []
                continue
            if line and not over:
                if block and re.match(r"\*", line):     # a footnote right under the text
                    pages[-1].append(block)
                    block = []
                block.append(line)
                continue
            if block and len("".join(block)) > 3:       # not a printer's mark or a speck
                pages[-1].append(block)
            block = []
            if over:
                pages.append([])
        return pages

    def is_note(self, block):
        return bool(MARK.match(block[0])) or \
            statistics.median(len(line) for line in block[:-1] or block) > self.longest

    def text(self, item=None, mend=True):
        """The paragraphs, footnotes after the ones they belong to, and the headings before them."""
        item = item or self.data["source"]
        if (item, mend) in self.found:
            return self.found[item, mend]
        pages = self.pages(item, mend)
        joined = Counter(w.lower() for page in pages for block in page for w in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", " ".join(block)))
        whole = []                  # [kind, text, page, what of it is on that page]; the kind is "heading", "text" or the footnote's author

        def flow(block):
            """A block's lines as one, words broken at a line's end joined."""
            text = ""
            for line in block:
                broken = re.search(r"([^\W\d_]+)-$", text)
                rest = re.match(r"[^\W\d_]+", line)
                if broken and rest:
                    hyphened = joined[f"{broken.group(1)}-{rest.group(0)}".lower()] > joined[(broken.group(1) + rest.group(0)).lower()]
                    text = (text if hyphened else text[:-1]) + line
                else:
                    text = f"{text} {line}".strip()
            return tidy(text)

        last = {"text": None, "note": None}     # where the last of each kind stands
        for number, page in enumerate(pages):
            notes, opened = False, False
            for block in page:
                heading = self.heading(block)
                note = not heading and (notes or self.is_note(block))
                if heading:
                    whole.append(["heading", heading, number, heading])
                    last["text"], notes, opened = None, False, False     # a page of its own, without the line over it
                    continue
                text = flow(block)
                before = last["note" if note else "text"]
                marked = MARK.match(text) if note else None
                ended = before is not None and re.search(r"[.!?:][\"'*†‡)]*$", before[1])
                goes_on = before is not None and not marked and (
                    note and before[2] != number or not note and (not ended or not opened and bool(re.match("[a-z]", text))))
                notes, opened = notes or note, opened or not note
                if goes_on:
                    cut = re.search(r"([^\W\d_]+)-$", before[1])
                    before[1] = before[1][:-1] + text if cut else f"{before[1]} {text}"
                    before[2:] = number, text
                    continue
                entry = [self.noter(number) if note else "text", text[marked.end():].strip() if marked else text, number, text]
                last["note" if note else "text"] = entry
                if note:
                    # After the paragraph that has its mark on this page, else after the last one.
                    mark = r"\*" if marked and marked.group(0) == "*" else r"[^\W\d_][.,;:!?\"']+ ?[tf†](?!\w)|†|‡"
                    near = [i for i, (kind, _, at, words) in enumerate(whole) if kind == "text" and at == number and re.search(mark, words)]
                    at = near[0] + 1 if near else next((i + 1 for i in range(len(whole) - 1, -1, -1) if whole[i][0] == "text"), len(whole))
                    while at < len(whole) and whole[at][0] not in ("text", "heading"):
                        at += 1
                    whole.insert(at, entry)
                else:
                    whole.append(entry)
        found = quiz.Page()
        for kind, text, *_ in whole:
            if kind == "heading":
                found.headings.setdefault(len(found.paragraphs) + 1, []).append(text)
            else:
                found.paragraphs.append(text if kind == "text" else f"[{kind}] {text}")
        self.found[item, mend] = found
        return found

    def heading(self, block):
        text = " ".join(block)
        return text if any(re.fullmatch(heading, text) for heading in self.data["headings"]) else None

    def differ(self):
        """The words the reading and another copy's do not share, for "misread" in book.json."""
        mine, other = (" ".join(self.text(item, mend)
                                .paragraphs).split() for item, mend in ((self.data["source"], True), (self.data["other"], False)))
        for op, a, b, c, d in difflib.SequenceMatcher(None, mine, other, autojunk=False).get_opcodes():
            if op != "equal":
                print(f"{' '.join(mine[max(0, a - 3):a])} [{' '.join(mine[a:b])} | {' '.join(other[c:d])}] {' '.join(mine[b:b + 2])}")

    def page(self, data, tab):
        return self.text()

    def main(self):
        if len(sys.argv) < 2:
            sys.exit(sys.modules["__main__"].__doc__)
        command, rest = sys.argv[1], sys.argv[2:]
        quiz.page = self.page
        data = quiz.book(self.name)
        if command == "tabs":
            total = [0, 0]
            for tab in data["tabs"]:
                numbers = quiz.covered(data, tab)
                words = sum(len(self.text().paragraphs[n - 1].split()) for n in numbers)
                rows = len(quiz.cards(data, tab))
                total = [total[0] + words, total[1] + rows]
                print(f"{tab['id']:4} {tab['name']:31} ¶{numbers[0]}-{numbers[-1]}, {words} words, {rows} cards")
            print(f"{len(data['tabs'])} tabs, {total[0]} words, {total[1]} cards")
        elif command == "differ":
            self.differ()
        elif command == "outline" and not rest:
            quiz.outline(data, {})
        elif command == "build":
            quiz.build(data)
        else:
            quiz.main(command, self.name, *rest)
            if command == "check":      # it has left by now if a card had an error
                print("no problems found")


def tidy(text):
    """Single spaces, none before a stop or inside quotation marks."""
    text = re.sub(r" ([;:!?,.])", r"\1", text)
    text = re.sub(r"(^|[\s(—])[\"“”'] (?=\S)", r'\1"', text)
    text = re.sub(r" [\"“”](?=$|[\s.,;:)—])", '"', text)
    return re.sub(r"\s+", " ", text.replace(" — ", "—")).strip()


def plain(text):
    """Text without its accents, as cards spell the book's words so that they can be typed."""
    text = text.replace("æ", "ae").replace("œ", "oe").replace("Æ", "Ae").replace("Œ", "Oe")
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


# The line over a page, with its number on either side, however the scan reads them.
NUMBER = r"\S{1,3}(?: \S{1,3}){0,2}|\S{1,7}"
OVER = re.compile(rf"(?:(?:{NUMBER}) )?T\S*e T\S+ C\S+ of A ?\S+[.,]?(?: (?:{NUMBER}))?")

SCAN = Scan("antimony", OVER, lambda page: "Waite" if page < 30 else "Kerckringius", 46)

if __name__ == "__main__":
    SCAN.main()
