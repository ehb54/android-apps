"""Quizzes on The Most Holy Trinosophia, attributed to the Comte de St. Germain, in Manly P.
Hall's edition (Los Angeles, 1933): the English translation of its twelve sections, Hall's two
introductory parts and his notes. The commands of tools/steiner/quiz.py, for this book; the
folder trinosophia holds its book.json, which names the workbook, the source and the tabs. A
card's "paragraphs" are numbered from 1 in each tab.

  trinosophia.py tabs                    the tabs, with paragraphs, words and cards
  trinosophia.py outline <tab>           a tab's paragraphs: number, words, first words
  trinosophia.py read    <tab> [from[-to]]   their text
  trinosophia.py check   [tab]           format, overlaps, and answers against their paragraphs
  trinosophia.py review  <tab> [from]    each paragraph with its cards, and which have none
  trinosophia.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)
  trinosophia.py french  <stretch>       the French of a section ("I"), to help where the English is garbled

The text is archive.org's reading of a later re-typing, fetched once into trinosophia/cache/
(git-ignored). The manuscript's section has the French and the English side by side, which the
reading gives in turns or on one line; `english` tells them apart. The words the manuscript
writes in Hebrew, Greek or its own characters are unreadable there and stand as [characters]."""
import re
import sys
from collections import Counter
from math import log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pages  # noqa: E402

BOOK = "trinosophia"
quiz = pages.quiz

FRENCH = set("le la les des du un une et je il elle qui que dans sur pour par avec est etoit etait de ce cette mes "
             "mon ma son sa ses au aux en se ne pas plus sous vous d l m j qu".split())
ENGLISH = set("the of and to in a i was it my by with which that his is on from he she at as were had not for its "
              "but this me you".split())
CHARACTERS = "[characters]"
SIGNS = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
COLUMN = 58     # characters: a longer line has both columns


def words(text):
    return re.findall(r"[a-z]+", text.lower())


def leaning(text):
    """Above 0 for English, below 0 for French, by their small words."""
    return sum((word in ENGLISH) - (word in FRENCH) for word in words(text))


class Columns:
    """Tells the two languages of the parallel text apart, by the words of what is plainly one of them."""

    def __init__(self, lines):
        self.french, self.english = Counter(FRENCH), Counter(ENGLISH)
        for block in pages.blocks(lines):
            if block and all(len(line) <= COLUMN for line in block):
                text = " ".join(block)
                side = leaning(text)
                if abs(side) > 1:
                    (self.english if side > 0 else self.french).update(words(text))

    def score(self, text):
        return sum(log((self.english[word] + 0.1) / (self.french[word] + 0.1)) for word in words(text))

    def split(self, line):
        """(French, English) of a line; one of them is empty where the line has a single column."""
        if len(line) <= COLUMN:
            return ("", line) if self.score(line) > 0 else (line, "")
        parts = line.split(" ")
        cuts = [n for n in range(len(parts) + 1) if len(" ".join(parts[:n])) <= COLUMN]
        cut = max(cuts, key=lambda n: self.score(" ".join(parts[n:])) - self.score(" ".join(parts[:n])))
        return " ".join(parts[:cut]), " ".join(parts[cut:])

    def sides(self, block):
        """A block's French lines and its English ones."""
        if all(len(line) <= COLUMN for line in block):
            text = " ".join(block)
            if not re.search(r"[A-Za-z]{2}.*[a-z]{2}", text) or not any(
                    word in self.english or word in self.french for word in words(text) if len(word) > 1):
                return [CHARACTERS], [CHARACTERS]
            return ([], block) if self.score(text) > 0 else (block, [])
        both = [self.split(line) for line in block]
        return [one for one, _ in both if one], [one for _, one in both if one]


def table(lines):
    """Hall's table of the signs of the zodiac, their alchemical processes and what these mean, whose
    columns the reading gives one after another: "Aries: Calcination: Expulsion ...", a line each."""
    blocks = [block for block in pages.blocks(lines) if block]
    signs, meanings = [], []
    waiting = ""
    for block in blocks:
        text = " ".join(block)
        named = re.match(rf"({'|'.join(SIGNS)})\b ?(.*)", text)
        if named:
            signs.append([named.group(1), named.group(2)])
        elif signs and not signs[-1][1] and len(text) < 40:
            signs[-1][1] = text
        else:
            for line in block:
                waiting = f"{waiting} {line}".strip()
                if re.search(r"\.\)?$", line):
                    meanings.append(waiting)
                    waiting = ""
    assert [sign for sign, _ in signs] == SIGNS and len(meanings) == 12 and not waiting, (signs, meanings)
    return [" / ".join(f"{sign}: {process}: {meaning}" for (sign, process), meaning in zip(signs, meanings))]


def translation(blocks):
    """The English translation's paragraphs. What a page's end or a word in the manuscript's own
    characters interrupts goes on in the same one."""
    whole = []
    for block in blocks:
        text = pages.join(block)
        if whole and (text == CHARACTERS or len(text) <= pages.SHORT or not text[0].isupper()
                      or not pages.ENDED.search(whole[-1])):
            whole[-1] += "" if text == CHARACTERS and whole[-1].endswith(CHARACTERS) else " " + text
        elif text != CHARACTERS:
            whole.append(text)
    return whole


found = {}


def stretch(data, name):
    """The paragraphs of one of book.json's stretches: from the line after "start" up to "until"."""
    if not found:
        found["lines"] = pages.lines(BOOK, data["source"])
        first = pages.place(found["lines"], data["parallel"]["start"])
        last = pages.place(found["lines"], data["parallel"]["until"])
        found["columns"] = Columns(found["lines"][first:last])
    if name not in found:
        part = data["stretches"][name]
        first = pages.place(found["lines"], part["start"]) + 1
        last = pages.place(found["lines"], part["until"]) if "until" in part else len(found["lines"])
        lines = [line for line in found["lines"][first:last] if line not in data["dropped"]]
        if part.get("parallel"):
            sides = [found["columns"].sides(block) for block in pages.blocks(lines) if block]
            texts = translation([english for _, english in sides if english])
        elif "table" in part:
            first, last = (lines.index(line) for line in part["table"])
            texts = pages.paragraphs(lines[:first]) + table(lines[first:last]) + pages.paragraphs(lines[last:])
        else:
            texts = pages.paragraphs(lines)
        found[name] = [pages.corrected(text, data["misread"]) for text in texts]
    return found[name]


def page(data, tab):
    """A tab's text: its stretches one after another, their paragraphs numbered through."""
    whole = quiz.Page()
    for name in tab["stretches"]:
        whole.headings[len(whole.paragraphs) + 1] = [data["stretches"][name]["title"]]
        whole.paragraphs += stretch(data, name)
    return whole


def french(data, name):
    stretch(data, name)
    part = data["stretches"][name]
    lines = found["lines"][pages.place(found["lines"], part["start"]) + 1:pages.place(found["lines"], part["until"])]
    print("\n\n".join(translation([one for one, _ in map(found["columns"].sides, filter(None, pages.blocks(lines))) if one])))


if __name__ == "__main__":
    if sys.argv[1:2] == ["french"]:
        french(quiz.book(BOOK), sys.argv[2])
    else:
        pages.run(BOOK, page, __doc__)
