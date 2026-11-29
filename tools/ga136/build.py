"""Builds the GA 136 quiz workbook from lecture-NN.tsv, with the standard library only.
Usage: build.py [outdir]   -> "GA 136 Spiritual Beings.xlsx", one tab (one quiz) per
lecture, in outdir (apps/quiz/samples by default; then regenerate the catalog).

Each line of lecture-NN.tsv is question, answer, and the paragraph(s) of the
lecture the answer comes from; only the first two go into the workbook."""
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
NAME = "GA 136 Spiritual Beings.xlsx"


def rows(lecture):
    lines = (HERE / f"lecture-{lecture:02}.tsv").read_text().splitlines()
    return [line.split("\t")[:2] for line in lines if line and not line.startswith("#")]


def sheet(cards):
    cell = lambda ref, text: f'<c r="{ref}" t="inlineStr"><is><t>{escape(text)}</t></is></c>'
    body = "".join(f'<row r="{n}">{cell(f"A{n}", a)}{cell(f"B{n}", b)}</row>' for n, (a, b) in enumerate(cards, 1))
    return ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<cols><col min="1" max="1" width="90" customWidth="1"/><col min="2" max="2" width="60" customWidth="1"/></cols>'
            f"<sheetData>{body}</sheetData></worksheet>")


def build(outdir):
    tabs = [(f"GA 136 Lecture {n:02}", rows(n)) for n in range(1, 11)]
    numbers = range(1, len(tabs) + 1)
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    files = {
        "[Content_Types].xml": '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{n}.xml" '
                  'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for n in numbers)
        + "</Types>",
        "_rels/.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{rel}"><sheets>'
        + "".join(f'<sheet name="{escape(name)}" sheetId="{n}" r:id="rId{n}"/>' for n, (name, _) in zip(numbers, tabs))
        + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Id="rId{n}" Type="{rel}/worksheet" Target="worksheets/sheet{n}.xml"/>' for n in numbers)
        + "</Relationships>",
        **{f"xl/worksheets/sheet{n}.xml": sheet(cards) for n, (_, cards) in zip(numbers, tabs)},
    }
    path = Path(outdir) / NAME
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as book:
        for name, xml in files.items():
            # A fixed date, so the same questions give the same file.
            book.writestr(zipfile.ZipInfo(name, (2026, 11, 28, 0, 0, 0)),
                          '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + xml, zipfile.ZIP_DEFLATED)
    print(path, sum(len(cards) for _, cards in tabs), "cards in", len(tabs), "tabs")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else HERE.parent.parent / "apps/quiz/samples")
