"""Picture quizzes on Manly P. Hall's The Secret Teachings of All Ages: the picture is the
question, its name the answer. A table a quiz, sta/pictures/<N name>.tsv, one card a line:

  picture   e45-159: an engraving, by its page in the scan and its number in the file; or
            p12-44: a color plate, likewise
  keep      the part of the picture to keep (left,top,right,bottom as fractions), or nothing for all
  blank     printed words to blank, because they would give the answer away (same form, ; between)
  answer    the picture's name
  after     a fact shown after the answer
  hint      shown when the player asks for it

  pictures.py fetch            the two scans from archive.org (18 MB), into cache/ (git-ignored)
  pictures.py extract          the pictures as the scans hold them, and the plates straightened
  pictures.py check            the tables: format, lengths, answers that a quiz has twice
  pictures.py sheets [dir]     every card with its picture and texts, to look at (default cache/sheets)
  pictures.py build            the quizzes, in apps/quiz/samples (then regenerate the catalog)

Needs Pillow and NumPy (tools/pictures' environment has both)."""
import hashlib
import io
import json
import re
import sys
import urllib.parse
import urllib.request
import zipfile
import zlib
from pathlib import Path

HERE = Path(__file__).parent
CACHE = HERE / "cache"
TABLES = HERE / "sta" / "pictures"
SAMPLES = HERE.parent.parent / "apps" / "quiz" / "samples"
AGENT = {"User-Agent": "quiz-tools"}
PLATES_ITEM = "secret-teachings-of-all-ages-original-first-edition-only-color-pictures-plates-manly-p.-hall"
SCANS = {
    "engravings": ("TheSecretTeachingsOfAllAgesManlyHall/The_Secret_Teachings_of_All_Ages_- _Manly_Hall.pdf",
                   "0ab50e93720965c9ab19f2f6d1b8e1b9"),
    "plates": (PLATES_ITEM + "/Secret Teachings of All Ages, Original First Edition ONLY Color Pictures Plates - Manly P. Hall.pdf", "df14f0ccda7282387f1da176b082cc5e"),
}
BOOKS = {"e": "engravings", "p": "plates"}
FIELDS = ["picture", "keep", "blank", "answer", "after", "hint"]
LONGEST = {"answer": 48, "after": 86, "hint": 72}  # characters: what fits beside a picture on a phone
SIDE = 1200               # a card's picture: its longer side at most
QUALITY = {"e": 65, "p": 82}  # as WebP: the engravings are nearly all enlarged, and gain nothing from more
ROOM = 970, 945           # what a phone 1080 pixels wide has for it; the app never enlarges one itself
INSET = 0.012             # how far inside its corners a plate is cut, so no edge of the paper shows
ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # as tools/wordlists writes them: the same content gives the same zip
CREDITS = """Pictures: from Manly P. Hall, The Secret Teachings of All Ages (San Francisco, 1928), in the public domain in the United States.
The engravings are Hall's reproductions of older prints (https://archive.org/details/TheSecretTeachingsOfAllAgesManlyHall).
The color plates are by J. Augustus Knapp, three of them by Mihran K. Serailian (https://archive.org/details/{plates}).
Cut out, and some words printed in them blanked, for these quizzes: tools/hall/ in https://github.com/ehb54/android-apps.
"""


def fetch():
    for book, (item, md5) in SCANS.items():
        path = CACHE / book / "book.pdf"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            request = urllib.request.Request("https://archive.org/download/" + urllib.parse.quote(item), headers=AGENT)
            path.write_bytes(urllib.request.urlopen(request, timeout=300).read())
        if hashlib.md5(path.read_bytes()).hexdigest() != md5:
            sys.exit(f"{path} is not the scan these tables were made from")


# Reading the scans. A PDF is numbered objects; a page names its pictures and draws each one
# with a matrix that says where. Just enough of the format is read for these two files.
def pdf_objects(path):
    data = path.read_bytes()
    objects, streams = {}, {}
    for found in re.finditer(rb"(?<!\d)(\d+) 0 obj\b", data):
        number, start = int(found[1]), found.end()
        end = data.find(b"endobj", start)
        stream = re.compile(rb"stream\r?\n").search(data, start, end if end > 0 else len(data))
        if not stream:
            objects[number] = data[start:end]
            continue
        head = data[start:stream.start()]
        length = re.search(rb"/Length\s+(\d+)(\s+0\s+R)?", head)
        size = int(length[1])
        if length[2]:
            size = int(re.search(rb"(?<!\d)%d 0 obj\s*(\d+)" % size, data)[1])
        objects[number], streams[number] = head, data[stream.end():stream.end() + size]
    for number in list(streams):  # objects packed into a stream
        if b"/ObjStm" in objects[number]:
            text = unpacked(objects, streams, number)
            count, first = (int(re.search(key + rb"\s+(\d+)", objects[number])[1]) for key in (rb"/N", rb"/First"))
            table = [int(n) for n in text[:first].split()[:2 * count]]
            ends = table[3::2] + [len(text) - first]
            for inner, begin, end in zip(table[::2], table[1::2], ends):
                objects.setdefault(inner, text[first + begin:first + end])
    return objects, streams


def unpacked(objects, streams, number):
    return zlib.decompress(streams[number]) if b"Flate" in objects[number] else streams[number]


def value(head, key):
    found = re.search(rb"/" + key + rb"(?![A-Za-z])\s*", head)
    return head[found.end():] if found else None


def followed(objects, text):
    found = re.match(rb"\s*(\d+) 0 R", text)
    return objects[int(found[1])] if found else text


def references(text):
    return [int(n) for n in re.findall(rb"(\d+) 0 R", text)]


def pages(objects):
    def walk(number, resources):
        head = objects[number]
        own = value(head, b"Resources")
        resources = own if own is not None else resources
        kids = value(head, b"Kids")
        if kids is None:
            yield head, resources
            return
        kids = followed(objects, kids)
        for kid in references(kids[kids.index(b"["):kids.index(b"]")]):
            yield from walk(kid, resources)
    root = next(head for head in objects.values() if re.search(rb"/Type\s*/Catalog", head))
    yield from walk(references(value(root, b"Pages"))[0], None)


def drawn(objects, streams, page):
    """The names of the pictures a page draws, in the order it draws them."""
    contents = value(page, b"Contents")
    if contents is None:
        return []
    ids = references(contents[:contents.index(b"]")] if contents.lstrip().startswith(b"[") else re.match(rb"\d+ 0 R", contents)[0])
    if len(ids) == 1 and ids[0] not in streams:
        ids = references(objects[ids[0]])
    text = b"\n".join(unpacked(objects, streams, i) for i in ids)
    return re.findall(rb"/([\w.+-]+)\s+Do(?!\w)", text)


def extract():
    import numpy as np
    from PIL import Image

    for book in SCANS:
        objects, streams = pdf_objects(CACHE / book / "book.pdf")
        folder, count = CACHE / book / "pictures", 0
        folder.mkdir(exist_ok=True)
        for at, (page, resources) in enumerate(pages(objects), 1):
            named = value(followed(objects, resources), b"XObject")
            if named is None:
                continue
            named = followed(objects, named)
            named = dict(re.findall(rb"/([\w.+-]+)\s+(\d+) 0 R", named[:named.index(b">>")]))
            for name in drawn(objects, streams, page):
                number = int(named.get(name, 0))
                if number and re.search(rb"/Subtype\s*/Image", objects[number]):
                    (folder / f"{at}-{number}.jpg").write_bytes(streams[number])
                    count += 1
        print(f"{book}: {count} pictures")
    corners = json.loads((TABLES / "corners.json").read_text())
    for picture, points in corners.items():  # top left, bottom left, bottom right, top right
        a, b, c, d = (np.array(p, float) for p in points)
        middle = (a + b + c + d) / 4
        a, b, c, d = (p + (middle - p) * INSET for p in (a, b, c, d))
        size = (round((np.linalg.norm(d - a) + np.linalg.norm(c - b)) / 2),
                round((np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2))
        path = CACHE / "plates" / "pictures" / f"{picture[1:]}.jpg"
        with Image.open(path) as photo:
            photo.convert("RGB").transform(size, Image.QUAD, [*a, *b, *c, *d], Image.BICUBIC).save(path.with_suffix(".png"))
    print(f"plates: {len(corners)} straightened")


def tables():
    """The quizzes: (name, its cards)."""
    for path in sorted(TABLES.glob("*.tsv")):
        lines = [line.split("\t") for line in path.read_text("utf-8").splitlines() if line and not line.startswith("#")]
        for line in lines:
            if len(line) != len(FIELDS):
                sys.exit(f"{path.name}: {len(line)} fields, not {len(FIELDS)}: {line}")
        yield "STA pictures " + path.stem, [dict(zip(FIELDS, line)) for line in lines]


def box(text, image):
    left, top, right, bottom = (float(n) for n in text.split(","))
    return round(left * image.width), round(top * image.height), round(right * image.width), round(bottom * image.height)


def card_picture(card):
    from PIL import Image, ImageDraw

    path = CACHE / BOOKS[card["picture"][0]] / "pictures" / f"{card['picture'][1:]}.png"
    if not path.exists():
        path = path.with_suffix(".jpg")
    with Image.open(path) as found:
        image = found.convert("RGB")
    for words in filter(None, card["blank"].split(";")):
        # In the paper's own shade: the box's lightest tenth.
        area = box(words, image)
        shades = sorted(zip(*(band.tobytes() for band in image.crop(area).split())), key=sum)
        ImageDraw.Draw(image).rectangle(area, fill=shades[len(shades) * 95 // 100])
    if card["keep"]:
        image = image.crop(box(card["keep"], image))
    image.thumbnail((SIDE, SIDE), Image.LANCZOS)
    scale = min(ROOM[0] / image.width, ROOM[1] / image.height)
    if scale > 1:
        image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    return image


def check():
    wrong, used = [], {}
    for quiz, cards in tables():
        answers = {}
        for card in cards:
            where = f"{quiz}: {card['picture']} {card['answer']}"
            for field, longest in LONGEST.items():
                if not card[field] or len(card[field]) > longest or card[field] != " ".join(card[field].split()):
                    wrong.append(f"{where}: {field} is empty, over {longest} characters or oddly spaced")
            if re.search(r" [?!]\S", f" {card['answer']} {card['after']} ") or re.search(r"(^| )\?", card["hint"]):
                wrong.append(f"{where}: a ? or ! that Quiz would read as a mark")
            if card["answer"].casefold() in answers:
                wrong.append(f"{where}: the answer of {answers[card['answer'].casefold()]} too")
            if card["picture"] in used:
                wrong.append(f"{where}: also in {used[card['picture']]}")
            answers[card["answer"].casefold()], used[card["picture"]] = card["picture"], quiz
            if set(re.findall(r"\w{5,}", card["answer"].casefold())) & set(re.findall(r"\w{5,}", card["hint"].casefold())):
                wrong.append(f"{where}: the hint has a word of the answer")
        print(f"{quiz}: {len(cards)} cards")
    print("\n".join(wrong) or "no problems found")
    return not wrong


def sheets(folder):
    from PIL import Image, ImageDraw, ImageFont

    folder.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("Arial.ttf", 15)
    except OSError:  # no Arial: Pillow's own font, without the accents
        font = ImageFont.load_default(15)
    for quiz, cards in tables():
        for start in range(0, len(cards), 8):
            sheet = Image.new("RGB", (4 * 470, 2 * 640), "white")
            draw = ImageDraw.Draw(sheet)
            for at, card in enumerate(cards[start:start + 8]):
                x, y = at % 4 * 470, at // 4 * 640
                picture = card_picture(card)
                scale = min(460 / picture.width, 540 / picture.height)
                picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.LANCZOS)
                sheet.paste(picture, (x + 5, y + 5))
                for row, text in enumerate((f"{card['picture']}  {card['answer']}", card["after"][:62], card["after"][62:], "? " + card["hint"][:60])):
                    draw.text((x + 5, y + 552 + row * 20), text, fill="black", font=font)
            sheet.save(folder / f"{quiz.split()[2]}-{start // 8 + 1}.png")


def build():
    if not check():
        sys.exit(1)
    for quiz, cards in tables():
        pictures, lines = [], []
        for card in cards:
            out = io.BytesIO()
            card_picture(card).save(out, "WEBP", quality=QUALITY[card["picture"][0]], method=6)
            name = f"sta-{card['picture']}.webp"
            pictures.append((name, out.getvalue()))
            lines += [f"!{name} {card['after']} ?{card['hint']}", card["answer"]]
        path = SAMPLES / f"{quiz}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in pictures + [(f"{quiz}.qzx", "\n".join(lines) + "\n"),
                                          ("CREDITS.txt", CREDITS.format(plates=PLATES_ITEM))]:
                info = zipfile.ZipInfo(name, date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
        print(f"{path.name}: {len(cards)} cards, {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "sheets":
        sheets(Path(sys.argv[2]) if len(sys.argv) > 2 else CACHE / "sheets")
    elif command == "check":
        sys.exit(0 if check() else 1)
    elif command in ("fetch", "extract", "build"):
        globals()[command]()
    else:
        sys.exit(__doc__)
