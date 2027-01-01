"""Picture quizzes on the engravings of Michael Maier's Atalanta Fugiens (1617; the edition of
1618): the picture is the question, its motto in our own English the answer. A table a quiz,
atalanta/pictures/<N name>.tsv, one card a line:

  picture   05: the emblem of that number, straightened by its frame's corners; or
            t1: a scene of the title page
  keep      the part of the picture to keep (left,top,right,bottom as fractions), or nothing for all
  blank     printed words to blank, because they would give the answer away (same form, ; between)
  answer    the motto
  after     a fact shown after the answer
  hint      shown when the player asks for it

  atalanta_pictures.py extract       the engravings, from the scan `atalanta.py fetch` got, into cache/ (git-ignored)
  atalanta_pictures.py check         the tables: format, lengths, answers that a quiz has twice
  atalanta_pictures.py sheets [dir]  every card with its picture and texts, to look at (default cache/sheets)
  atalanta_pictures.py build         the quizzes, in apps/quiz/samples (then regenerate the catalog)

Needs Pillow (tools/pictures' environment has it) and, for `extract`, Ghostscript (gs)."""
import io
import json
import re
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import atalanta  # noqa: E402

CACHE = atalanta.CACHE
TABLES = HERE / "atalanta" / "pictures"
SAMPLES = HERE.parent.parent / "apps" / "quiz" / "samples"
FIELDS = ["picture", "keep", "blank", "answer", "after", "hint"]
LONGEST = {"answer": 48, "after": 86, "hint": 72}  # characters: what fits beside a picture on a phone
ROOM = 970, 945           # what a phone 1080 pixels wide has for it; the app never enlarges one itself
DOTS = 500                # the scan's own resolution
QUALITY = 60              # as WebP
ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # as tools/wordlists writes them: the same content gives the same zip
CREDITS = """Pictures: engravings from Michael Maier, Atalanta Fugiens (Oppenheim: Hieronymus Galler for Johann Theodor de Bry, 1618), in the public domain. The engraver is usually held to be Matthaeus Merian.
Scan: Getty Research Institute, https://archive.org/details/atalantafugiensh00maie
Cut out and straightened for these quizzes: tools/alchemy/ in https://github.com/ehb54/android-apps.
"""


def plate(name):
    return CACHE / "plates" / f"{name}.png"


def extract():
    """The pages with the engravings, as sharp as the scan has them."""
    with ThreadPoolExecutor(8) as pool:
        for number in range(1, 51):
            pool.submit(atalanta.ghostscript, 9 + 4 * number, plate(f"{number:02}"), "-sDEVICE=png16m", f"-r{DOTS}")
        pool.submit(atalanta.ghostscript, 1, plate("title"), "-sDEVICE=png16m", f"-r{DOTS}")
    print(f"{len(list(plate('title').parent.glob('*.png')))} pages in {plate('title').parent}")


def tables():
    """Each quiz's name and its cards."""
    for path in sorted(TABLES.glob("*.tsv")):
        rows = [line.split("\t") for line in path.read_text("utf-8").splitlines() if line and not line.startswith("#")]
        yield f"ATF pictures {path.stem}", [dict(zip(FIELDS, row + [""] * (len(FIELDS) - len(row)))) for row in rows]


def box(part, image):
    left, top, right, bottom = (float(n) for n in part.split(","))
    return round(left * image.width), round(top * image.height), round(right * image.width), round(bottom * image.height)


def straightened(image, corners):
    """What lies between four corners (from the top left, clockwise), as a rectangle."""
    from PIL import Image

    (ax, ay), (bx, by), (cx, cy), (dx, dy) = corners
    width = round((abs(bx - ax) + abs(cx - dx)) / 2)
    height = round((abs(dy - ay) + abs(cy - by)) / 2)
    return image.transform((width, height), Image.Transform.QUAD, (ax, ay, dx, dy, cx, cy, bx, by), Image.Resampling.BICUBIC)


def card_picture(card):
    from PIL import Image, ImageDraw

    name = card["picture"]
    with Image.open(plate("title" if name[0] == "t" else name)) as found:
        image = found.convert("RGB")
    if name[0] != "t":
        image = straightened(image, json.loads((TABLES / "corners.json").read_text())[name])
    for words in filter(None, card["blank"].split(";")):
        # In the paper's own shade: nearly the box's lightest.
        area = box(words, image)
        shades = sorted(zip(*(band.tobytes() for band in image.crop(area).split())), key=sum)
        ImageDraw.Draw(image).rectangle(area, fill=shades[len(shades) * 95 // 100])
    if card["keep"]:
        image = image.crop(box(card["keep"], image))
    scale = min(ROOM[0] / image.width, ROOM[1] / image.height)
    return image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)


def check():
    wrong, used = [], {}
    for quiz, cards in tables():
        answers = {}
        for card in cards:
            where = f"{quiz}: {card['picture']} {card['answer']}"
            for field, longest in LONGEST.items():
                if not card[field] or len(card[field]) > longest or card[field] != " ".join(card[field].split()):
                    wrong.append(f"{where}: {field} is empty, over {longest} characters ({len(card[field])}) or oddly spaced")
            if re.search(r" [?!]\S", f" {card['answer']} {card['after']} ") or re.search(r"(^| )\?", card["hint"]):
                wrong.append(f"{where}: a ? or ! that Quiz would read as a mark")
            if card["answer"].casefold() in answers:
                wrong.append(f"{where}: the answer of {answers[card['answer'].casefold()]} too")
            if card["picture"] in used:
                wrong.append(f"{where}: also in {used[card['picture']]}")
            answers[card["answer"].casefold()], used[card["picture"]] = card["picture"], quiz
            both = set(re.findall(r"\w{5,}", card["answer"].casefold())) & set(re.findall(r"\w{5,}", card["hint"].casefold()))
            if both:
                wrong.append(f"{where}: the hint has a word of the answer: {', '.join(both)}")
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
        with ThreadPoolExecutor(8) as pool:
            pictures = list(pool.map(card_picture, cards))
        for start in range(0, len(cards), 6):
            sheet = Image.new("RGB", (3 * 630, 2 * 690), "white")
            draw = ImageDraw.Draw(sheet)
            for at, (card, picture) in enumerate(zip(cards[start:start + 6], pictures[start:start + 6])):
                x, y = at % 3 * 630, at // 3 * 690
                scale = min(620 / picture.width, 600 / picture.height)
                picture = picture.resize((round(picture.width * scale), round(picture.height * scale)), Image.Resampling.LANCZOS)
                sheet.paste(picture, (x + 5, y + 5))
                for row, text in enumerate((f"{card['picture']}  {card['answer']}", card["after"], "? " + card["hint"])):
                    draw.text((x + 5, y + 612 + row * 22), text, fill="black", font=font)
            sheet.save(folder / f"{quiz.split()[2]}-{start // 6 + 1}.png")


def webp(card):
    out = io.BytesIO()
    card_picture(card).save(out, "WEBP", quality=QUALITY, method=6)
    return out.getvalue()


def build():
    if not check():
        sys.exit(1)
    for quiz, cards in tables():
        with ThreadPoolExecutor(8) as pool:
            pictures = [(f"atf-{card['picture']}.webp", data) for card, data in zip(cards, pool.map(webp, cards))]
        lines = []
        for card, (name, _) in zip(cards, pictures):
            lines += [f"!{name} {card['after']} ?{card['hint']}", card["answer"]]
        path = SAMPLES / f"{quiz}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in pictures + [(f"{quiz}.qzx", "\n".join(lines) + "\n"), ("CREDITS.txt", CREDITS)]:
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
    elif command in ("extract", "build"):
        globals()[command]()
    else:
        sys.exit(__doc__)
