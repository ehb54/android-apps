"""Quizzes in English on Michael Maier's Atalanta Fugiens (1617), in the Latin and German of the
Oppenheim edition of 1618. The commands of tools/steiner/quiz.py that fit a book read from
pictures of its pages; the folder atalanta holds its book.json, which names the workbook, the
source and the tabs. A card's "paragraphs" are the book's own page numbers.

  atalanta.py fetch              the scan from archive.org (33 MB), a picture of every page and the
                                 machine's reading of it, into atalanta/cache/ (git-ignored)
  atalanta.py tabs               the tabs, with their emblems, pages and cards
  atalanta.py pages  <tab>       the pictures of a tab's pages, to read
  atalanta.py check  [tab]       format, overlaps, lengths
  atalanta.py review <tab> [emblem]   each page's picture with the cards that cite it, and which have none
  atalanta.py find   <pattern>   the pages where the machine's reading (a poor one) matches
  atalanta.py build              the workbook, in apps/quiz/samples (then regenerate the catalog)

Emblem N fills four pages from 8 + 4N: the fugue with the German verses, the emblem with its motto and
Latin epigram, and the discourse on two. `fetch` needs Ghostscript (gs); `check` and `build` need only the cards."""
import hashlib
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
BOOK = "atalanta"
CACHE = HERE / BOOK / "cache"
AGENT = {"User-Agent": "quiz-tools"}
SCAN = "https://archive.org/download/atalantafugiensh00maie/atalantafugiensh00maie.pdf"
MD5 = "bac52aba86407b07e67a0b15a331f93c"
BEFORE = 8          # the PDF's pages before the book's first, the title page
LAST = 214          # the errata's last page; the numbered ones end at 211
PARTS = ("the fugue, the motto and epigram in German", "the emblem, its motto and epigram", "discourse", "discourse, end")


def scan():
    path = CACHE / SCAN.rpartition("/")[2]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(SCAN, headers=AGENT), timeout=300).read())
    if hashlib.md5(path.read_bytes()).hexdigest() != MD5:
        sys.exit(f"{path} is not the scan these cards were made from")
    return path


def ghostscript(number, out, *options):
    """One page of the book, by its own number, as Ghostscript writes it."""
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", *options, f"-dFirstPage={number + BEFORE}",
                        f"-dLastPage={number + BEFORE}", f"-sOutputFile={out}", str(scan())], check=True)


def picture(number):
    return CACHE / "pages" / f"{number:03}.png"


def reading(number):
    return CACHE / "text" / f"{number:03}.txt"


def fetch():
    scan()
    with ThreadPoolExecutor(8) as pool:
        for number in range(1, LAST + 1):
            pool.submit(ghostscript, number, picture(number), "-sDEVICE=pnggray", "-r200")
            pool.submit(ghostscript, number, reading(number), "-sDEVICE=txtwrite")
    print(f"{len(list(picture(1).parent.glob('*.png')))} pages in {picture(1).parent}")


def about(number):
    """What a page of the book holds."""
    if number < 12 or number > 211:
        return {1: "title page", 2: "the author's epigram", 11: "blank", 212: "index of the fugues"}.get(
            number, "dedication" if number < 6 else "preface" if number < 12 else "to the music lover, and errata")
    return f"emblem {(number - 8) // 4}: {PARTS[number % 4]}"


def page(data, tab):
    """The whole book, a paragraph a page: only what it holds, since its text is read from the pictures."""
    whole = quiz.Page()
    whole.paragraphs = [about(number) for number in range(1, LAST + 1)]
    return whole


quiz.page = page


def tabs():
    data = quiz.book(BOOK)
    for tab in data["tabs"]:
        print(f"{tab['id']} {tab['name']:31} pages {tab['from']}-{tab['to']}, {len(quiz.cards(data, tab))} cards")


def pages(tab):
    for number in quiz.covered(quiz.book(BOOK), quiz.find(quiz.book(BOOK), tab)):
        print(f"[{number}] {about(number)}: {picture(number)}")


def review(tab, emblem=None):
    data = quiz.book(BOOK)
    tab = quiz.find(data, tab)
    rows = quiz.cards(data, tab)
    cited = {p for row in rows for p in quiz.paragraphs(row)}
    for number in quiz.covered(data, tab):
        if emblem and (number - 8) // 4 != int(emblem):
            continue
        print(f"[{number}] {about(number)}: {picture(number)}" + ("" if number in cited else "   (no card)"))
        for question, answer, places in rows:
            if int(places.split(",")[0]) == number:
                print(f"   Q {question}\n   A {answer}" + (f"   ({places})" if places != str(number) else ""))


def find(pattern):
    for number in range(1, LAST + 1):
        if reading(number).exists():
            text = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", reading(number).read_text("utf-8", "replace")))
            for hit in re.finditer(pattern, text, re.I):
                print(f"[{number}] {about(number)}: ...{text[max(0, hit.start() - 50):hit.end() + 50]}...")


if __name__ == "__main__":
    command, *rest = sys.argv[1:] or [""]
    if command in ("fetch", "tabs", "pages", "review", "find"):
        globals()[command](*rest)
    elif command in ("check", "build"):
        quiz.main(command, BOOK, *rest)
    else:
        sys.exit(__doc__)
