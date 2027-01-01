"""The picture quiz on Splendor Solis: a card shows one of the 22 paintings of the manuscript,
as the plates of the edition of 1920 print them, and asks what it shows. The table is
splendor/pictures/1 The 22 paintings.tsv, one card a line, with the fields of
tools/hall/pictures.py, whose checks and sheets it uses:

  picture   the page of the scan that holds the plate
  keep      the part of the page to keep (left,top,right,bottom as fractions)
  blank     words to blank because they would give the answer away (same form, ; between)
  answer    what the painting shows
  after     what the treatise or J. K. says of it, shown after the answer
  hint      shown when the player asks for it

  splendor_pictures.py fetch            the scan from archive.org (12 MB), into cache/ (git-ignored)
  splendor_pictures.py extract          the 22 plates' pages as pictures (needs Ghostscript)
  splendor_pictures.py check            the table: format, lengths, answers it has twice
  splendor_pictures.py sheets [dir]     every card with its picture and texts, to look at
  splendor_pictures.py build            the quiz, in apps/quiz/samples (then regenerate the catalog)

Needs Pillow (tools/pictures' environment has it)."""
import hashlib
import io
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "hall"))
import pictures  # noqa: E402

CACHE = HERE / "splendor" / "cache"
TABLES = HERE / "splendor" / "pictures"
SCAN = CACHE / "splendorsolisalc00tris.pdf"
SOURCE = "https://archive.org/download/splendorsolisalc00tris/splendorsolisalc00tris.pdf"
MD5 = "7033d936573ea5304325900f2278a8b9"
DPI = 250  # what the scan's pictures hold; more only enlarges them
QUALITY = 80
CREDITS = """Pictures: the 22 paintings of the manuscript Splendor Solis of 1582 in the British Museum, from the plates of
Splendor Solis: Alchemical Treatises of Solomon Trismosin, explained by J. K. (London: Kegan Paul, Trench, Trubner & Co., 1920),
in the public domain in the United States (https://archive.org/details/splendorsolisalc00tris).
Cut out for this quiz: tools/alchemy/ in https://github.com/ehb54/android-apps.
"""


def fetch():
    if not SCAN.exists():
        SCAN.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(SOURCE, headers=pictures.AGENT)
        SCAN.write_bytes(urllib.request.urlopen(request, timeout=300).read())
    if hashlib.md5(SCAN.read_bytes()).hexdigest() != MD5:
        sys.exit(f"{SCAN} is not the scan this table was made from")


def extract():
    (CACHE / "plates").mkdir(exist_ok=True)
    for _, cards in tables():
        for card in cards:
            page = card["picture"]
            subprocess.run(["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m", f"-r{DPI}", "-dInterpolateControl=1",
                            f"-dFirstPage={page}", f"-dLastPage={page}", f"-sOutputFile={CACHE / 'plates' / f'p{page}.png'}", str(SCAN)], check=True)
        print(f"{len(cards)} plates")


def tables():
    """The quiz as pictures.tables gives Hall's: (name, its cards)."""
    for path in sorted(TABLES.glob("*.tsv")):
        lines = [line.split("\t") for line in path.read_text("utf-8").splitlines() if line and not line.startswith("#")]
        for line in lines:
            if len(line) != len(pictures.FIELDS):
                sys.exit(f"{path.name}: {len(line)} fields, not {len(pictures.FIELDS)}: {line}")
        yield "SPS pictures " + path.stem, [dict(zip(pictures.FIELDS, line)) for line in lines]


def card_picture(card):
    from PIL import Image, ImageDraw

    with Image.open(CACHE / "plates" / f"p{card['picture']}.png") as found:
        image = found.convert("L")
    for words in filter(None, card["blank"].split(";")):
        area = pictures.box(words, image)
        shades = sorted(image.crop(area).tobytes())
        ImageDraw.Draw(image).rectangle(area, fill=shades[len(shades) // 2])
    image = image.crop(pictures.box(card["keep"], image))
    image.thumbnail((pictures.SIDE, pictures.SIDE), Image.LANCZOS)
    scale = min(pictures.ROOM[0] / image.width, pictures.ROOM[1] / image.height)
    if scale > 1:
        image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    return image.convert("RGB")


def build():
    if not pictures.check():
        sys.exit(1)
    for quiz, cards in tables():
        files, lines = [], []
        for card in cards:
            out = io.BytesIO()
            card_picture(card).save(out, "WEBP", quality=QUALITY, method=6)
            name = f"sps-{card['picture']}.webp"
            files.append((name, out.getvalue()))
            lines += [f"!{name} {card['after']} ?{card['hint']}", card["answer"]]
        path = pictures.SAMPLES / f"{quiz}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in files + [(f"{quiz}.qzx", "\n".join(lines) + "\n"), ("CREDITS.txt", CREDITS)]:
                info = zipfile.ZipInfo(name, date_time=pictures.ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
        print(f"{path.name}: {len(cards)} cards, {path.stat().st_size // 1024} KB")


pictures.tables, pictures.card_picture = tables, card_picture

if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "sheets":
        pictures.sheets(Path(sys.argv[2]) if len(sys.argv) > 2 else CACHE / "sheets")
    elif command == "check":
        sys.exit(0 if pictures.check() else 1)
    elif command in ("fetch", "extract", "build"):
        globals()[command]()
    else:
        sys.exit(__doc__)
