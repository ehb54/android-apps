"""Quizzes on Jessie L. Weston's From Ritual to Romance (1920). The commands of tools/steiner/quiz.py,
for this book; the folder ritual holds its book.json, which names the workbook, the source and the tabs.
A card's "paragraphs" are numbered from 1 in each tab (chapter IX, in two tabs, is numbered through).

  ritual.py tabs                    the tabs, with chapters, paragraphs, words and cards
  ritual.py outline <tab>           a tab's paragraphs: number, words, first words
  ritual.py read    <tab> [from[-to]]   their text
  ritual.py check   [tab]           format, overlaps, and answers against their paragraphs
  ritual.py review  <tab> [from]    each paragraph with its cards, and which have none
  ritual.py build                   the workbook, in apps/quiz/samples (then regenerate the catalog)

The text is Project Gutenberg's ebook 4090, fetched once into ritual/cache/ (git-ignored).
`build` needs only the cards. Weston's longer notes stand after the paragraph that cites them."""
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import malory  # noqa: E402

SHORT = 25          # a block of at most so many words (a quotation) joins the paragraph before it
NOTE = 25           # a note of fewer words is a bare reference, and left out


def book(source):
    """The preface and the chapters by name ("IX"): each a heading and its paragraphs."""
    texts, notes, name, chapter, number = {}, {}, None, None, None
    place = "front"
    # Gutenberg's own remark on a passage it gives in English for Weston's Greek.
    remark = re.compile(r" ?\[\*\*\* Note: [^\]]*\*\*\*\]")
    for text in malory.blocks(malory.text_lines("ritual", source)):
        text = remark.sub("", text)
        heading = re.fullmatch(r"CHAPTER ([XVI]+)( .+)?", text)
        if text == "Preface":
            name = "Preface"
            texts[name] = ("Preface", [])
        elif text == "CONTENTS":
            name, place = None, "contents"
        elif text == "NOTES":
            place = "notes"
        elif heading and place == "notes":
            chapter = heading.group(1)
        elif heading:               # the contents name the chapters first, and are overwritten
            name = heading.group(1)
            texts[name] = (f"Chapter {name}.{heading.group(2) or ''}", [])
        elif place == "notes":
            cited = re.match(r"\[(\d+)\] ", text)
            if cited:
                number = int(cited.group(1))
                notes[chapter, number] = text[cited.end():]
            elif (chapter, number) in notes and number:
                notes[chapter, number] += " / " + text
        elif name:
            paragraphs = texts[name][1]
            if paragraphs and len(text.split()) <= SHORT:
                paragraphs[-1] += " / " + text
            else:
                paragraphs.extend(malory.pieces(text))
    found = {}
    for name, (heading, paragraphs) in texts.items():
        found[name] = (heading, [])
        for paragraph in paragraphs:
            found[name][1].append(paragraph)
            for n in re.findall(r"\[(\d+)\]", paragraph):
                note = notes.get((name, int(n)), "")
                if len(note.split()) >= NOTE:
                    found[name][1].append(f"[Weston's note {n}] {note}")
    return found


if __name__ == "__main__":
    malory.run("ritual", __doc__, book)
