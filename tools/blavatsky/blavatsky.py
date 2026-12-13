"""Quizzes on H. P. Blavatsky's works, in the editor's own edition: The Secret Doctrine (1888),
abridged and edited as suggested by Rudolf Steiner. The commands of tools/steiner/quiz.py, for
that edition; each work is a folder (sd) whose book.json names its workbook, the edited text's
files and the tabs; a card's "paragraphs" are the edited text's paragraphs, numbered from 1 for
each tab.

  blavatsky.py tabs    <work>                 the tabs, with paragraphs, words and cards
  blavatsky.py outline <work> <tab>           a tab's paragraphs: number, words, first words
  blavatsky.py read    <work> <tab> [from[-to]]   their text
  blavatsky.py check   <work> [tab]           format, overlaps, and answers against their paragraphs
  blavatsky.py review  <work> <tab> [from]    each paragraph with its cards, and which have none
  blavatsky.py build   [work ...]             the workbooks, in apps/quiz/samples (then regenerate the catalog)

The edition is not published yet, so its text stays out of the repository: BLAVATSKY_EDITION,
in tools/local.env (git-ignored) or the environment, names the folder it is kept in, and
book.json's "volumes" are its files there. `build` needs only the cards."""
import os
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "steiner"))
import quiz  # noqa: E402

quiz.HERE = HERE
LOCAL = HERE.parent / "local.env"


def edition():
    """The folder the edition is kept in, from the environment or tools/local.env."""
    folder = os.environ.get("BLAVATSKY_EDITION")
    if not folder and LOCAL.exists():
        for line in LOCAL.read_text().splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "BLAVATSKY_EDITION":
                folder = value.strip().strip("\"'")
    if not folder:
        sys.exit("Set BLAVATSKY_EDITION in tools/local.env to the folder the edition is kept in.")
    return Path(os.path.expanduser(folder))


# --- The edited text ---------------------------------------------------------------------

def inline(text):
    """A line's Markdown as plain text: signs drawn as pictures by their description, no
    emphasis marks or HTML tags. The page marks (⟨I 4⟩), omissions […] and rewritten words
    ⟦ ⟧ stay, for checking against the book."""
    text = re.sub(r"!\[(?:Figure: )?([^\]]*)\]\([^)]*\)", r"[\1]", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def blocks(path):
    """A volume's text as (line, kind, text) for each heading, figure and paragraph, up to the
    editor's notes after the closing rule. Quotations and verse lose their "> "; a block's
    lines (verse, a table's rows) are joined with " / "; footnotes say they are."""
    found = []
    lines = path.read_text("utf-8").split("\n")
    block, first = [], 0
    for number, line in enumerate(lines + [""], 1):
        if line.strip() == "---":
            break
        if line.strip():
            if not block:
                first = number
            block.append(line)
            continue
        if not block:
            continue
        if len(block) == 1 and block[0].startswith("#"):
            found.append((first, "heading", inline(block[0].lstrip("#"))))
        elif len(block) == 1 and re.fullmatch(r"(⟨[^⟩]+⟩ )?!\[Figure: [^\]]*\]\([^)]*\)", block[0].strip()):
            found.append((first, "figure", inline(block[0])))
        else:
            rows = [re.sub(r"^>\s?", "", row) for row in block if not re.fullmatch(r"[|:\- ]+", row)]
            rows = [row.strip().strip("|").replace(" | ", " · ") if row.startswith("|") else row for row in rows]
            text = inline(" / ".join(row.strip() for row in rows if inline(row)))  # bold may run over lines
            if block[0].startswith("<small>"):
                text = "Footnote: " + text
            found.append((first, "paragraph", text))
        block = []
    return found


volumes = {}


def volume(data, number):
    if number not in volumes:
        volumes[number] = blocks(edition() / data["volumes"][number - 1])
    return volumes[number]


def starts(data):
    """Where each tab begins in its volume: the block holding its "start", the "nth" such
    block (1 by default) after the previous tab's start in that volume; the first tab of a
    volume may leave "start" out and begin at its first heading after the title."""
    places = {}
    last = {}
    for tab in data["tabs"]:
        text = volume(data, tab["vol"])
        after = last.get(tab["vol"], 1)         # skip the volume's title and the edition's note
        if "start" not in tab:
            index = next(i for i, b in enumerate(text) if i >= after and b[1] == "heading")
        else:
            hits = [i for i, b in enumerate(text) if i >= after and tab["start"] in b[2]]
            assert len(hits) >= tab.get("nth", 1), f"tab {tab['id']}: no {tab['start']!r} after the tab before"
            index = hits[tab.get("nth", 1) - 1]
        places[tab["id"]] = index
        last[tab["vol"]] = index + 1
    return places


def page(data, tab):
    """A tab's paragraphs, numbered from 1, with the headings and figures before them: from
    its start to the next tab's start in the same volume, or the end of the volume. A
    paragraph of 60 characters or less joins the one before it, as on the archive's pages."""
    places = starts(data)
    begin = places[tab["id"]]
    later = [places[t["id"]] for t in data["tabs"] if t["vol"] == tab["vol"] and places[t["id"]] > begin]
    end = min(later, default=None)
    whole = quiz.Page()
    for line, kind, text in volume(data, tab["vol"])[begin:end]:
        if kind != "paragraph":
            whole.headings.setdefault(len(whole.paragraphs) + 1, []).append(text)
        elif len(text) <= 60 and whole.paragraphs:
            whole.paragraphs[-1] += " / " + text
        else:
            whole.paragraphs.append(text)
    return whole


quiz.page = page


def plain(text):
    """Text without its accents, as cards spell the edition's words so that they can be typed
    (Brahmâ as Brahma, Phœbe as Phoebe)."""
    text = text.replace("æ", "ae").replace("œ", "oe").replace("Æ", "Ae").replace("Œ", "Oe")
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def check(data, tab):
    """quiz.py's check, against the text without its accents."""
    def plain_page(data, tab):
        found = page(data, tab)
        found.paragraphs = [plain(p) for p in found.paragraphs]
        return found
    quiz.page = plain_page
    try:
        return checking(data, tab)
    finally:
        quiz.page = page


checking, quiz.check = quiz.check, check


def tabs(name):
    data = quiz.book(name)
    for tab in data["tabs"]:
        paragraphs = page(data, tab).paragraphs
        words = sum(len(p.split()) for p in paragraphs)
        print(f"{tab['id']:4} {tab['name']:31} ¶1-{len(paragraphs)} {words} words, {len(quiz.cards(data, tab))} cards")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "tabs":
        tabs(sys.argv[2])
    else:
        quiz.main(*sys.argv[1:])
