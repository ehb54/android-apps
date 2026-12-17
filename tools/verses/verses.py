"""German words of Rudolf Steiner's verses: the Anthroposophischer Seelenkalender (52 weeks) and
the Grundsteinspruch (both versions), as German -> English word quizzes with each German word
spoken after the answer, from the commonest words to the rarest (README.md).

  verses.py forms               words/forms.tsv: every word form of the verses as written (a line's
                                capital kept: Denken is not denken), with its count, where it is
                                first, and a gloss the other lists have
  verses.py check               checks words/review.tsv against the forms: every form decided once,
                                no English gloss used twice, every kept word given a level
  verses.py levels              how many words each level holds, and each level's words
  verses.py text                the verses as the quizzes carry them (paragraphs)
  verses.py build               the quizzes, apps/quiz/samples/Steiner verses N <level>.zip (with
                                sounds where tools/sounds has made them; then regenerate the catalog)
"""
import collections
import csv
import hashlib
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parent.parent
WORDS = HERE / "words"
SAMPLES = REPO / "apps/quiz/samples"
SOUNDS = REPO / "tools/sounds"
READING = REPO / "tools/reading/words"
WORDLISTS = REPO / "tools/wordlists"
TEXTS = [("SK", HERE / "seelenkalender.txt"), ("GS", HERE / "grundstein.txt")]
# Words in these lines are Latin or names of the hierarchies, not German: left out.
FOREIGN = re.compile(r"^(Ex Deo nascimur|In Christo morimur|Per spiritum sanctum reviviscimus)\.$"
                     r"|^(Seraphim, Cherubim, Throne|Kyriotetes, Dynamis, Exusiai|Archai, Archangeloi, Angeloi),$")
TOKEN = re.compile(r"[A-Za-zÄÖÜäöüß]+(?:['’][A-Za-zÄÖÜäöüß]+|['’](?=\s|$|[,.;:!?])|-[A-Za-zÄÖÜäöüß]+)*-?")
KINDS = ["noun", "verb", "adj", "adv", "small"]
# English verbs with no infinitive: können is "can", not "to can".
MODALS = {"can", "may", "must", "shall"}
# The levels, commonest first: the file name's number and name (a quiz each). Levels 1 to 5 go by
# how common a word is (README.md, From easy to hard); 6 to 8 are the compounds no general text
# has, most of them Steiner's own, by their first part.
LEVELS = {
    1: "Basic words",
    2: "Common words",
    3: "Less common words",
    4: "Uncommon words",
    5: "Rare words",
    6: "World compounds",
    7: "Soul compounds",
    8: "Other compounds",
}
ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # as tools/wordlists writes them: the same content gives the same zip


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def write_tsv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fields, delimiter="\t", quoting=csv.QUOTE_NONE, lineterminator="\n",
                             extrasaction="ignore")
        out.writeheader()
        out.writerows(rows)


def verses():
    """[(place, heading, [lines])] of both texts: place "SK 1" (week 1) or "GS I" (a part of
    the Grundsteinspruch; "GS I" again for the second version's)."""
    found = []
    for source, path in TEXTS:
        heading, lines = None, []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# ") or not line.strip():
                continue
            m = re.fullmatch(r"== (.+) ==", line)
            if m:
                if heading:
                    found.append((place(source, heading), heading, lines))
                heading, lines = m.group(1), []
            else:
                lines.append(unicodedata.normalize("NFC", line.strip()))
        found.append((place(source, heading), heading, lines))
    return found


def place(source, heading):
    if source == "SK":
        return f"SK {int(heading.split('.')[0])}"
    return f"GS {heading.rsplit('· ', 1)[1]}"


def tokens():
    """(form as written, place, line) for every German word of the verses, in order."""
    for where, _, lines in verses():
        for line in lines:
            if FOREIGN.search(line):
                continue
            for m in TOKEN.finditer(line):
                yield m.group(0).replace("’", "'"), where, line


# --- forms --------------------------------------------------------------------

def glosses():
    """{form (case folded): [(kind, german, english, from)]} that the reviewed lists have: the
    reading lists' forms and glosses, then the word lists' nouns and verbs."""
    found = collections.defaultdict(list)

    def add(form, entry):
        if entry not in found[form.casefold()]:
            found[form.casefold()].append(entry)

    review = {(r["lemma"], r["kind"]): r for r in read_tsv(READING / "review.tsv") if r["decision"] == "keep"}
    for r in read_tsv(READING / "counts.tsv"):
        g = review.get((r["lemma"], r["kind"]))
        if g:
            for form in [r["lemma"]] + r["forms"].split("; "):
                add(form, (g["part"], g["german"], g["english"], "reading"))
    for name in ["core", "fairytales", "children", "goethe", "history"]:
        for r in read_tsv(WORDLISTS / name / "review.tsv"):
            if r["decision"] == "keep":
                add(r["lemma"], ("noun", f"{r['article']} {r['lemma']}".strip(), r["english"], name))
        for r in read_tsv(WORDLISTS / name / "verb-review.tsv"):
            if r["decision"] == "keep":
                verb = r["infinitive"] or r["lemma"]
                add(verb, ("verb", verb, r["english"], name))
                for part in r["forms"].split(", "):
                    for form in part.split():
                        if form not in ("sich", "hat", "ist"):  # a perfect's auxiliary
                            add(form, ("verb", verb, r["english"], name))
    return found


def forms():
    counts, first, seen, example = collections.Counter(), {}, collections.defaultdict(set), {}
    for form, where, line in tokens():
        key = form
        counts[key] += 1
        seen[key].add(form)
        first.setdefault(key, where)
        example.setdefault(key, line)
    known = glosses()
    rows = []
    for key in counts:
        g = known.get(key.rstrip("-").casefold(), [])
        rows.append({"form": key, "count": counts[key],
                     "first": first[key], "example": example[key],
                     "known": " | ".join(f"{k} {de} = {en} ({src})" for k, de, en, src in g[:4])})
    WORDS.mkdir(exist_ok=True)
    write_tsv(WORDS / "forms.tsv", rows, ["form", "count", "first", "example", "known"])
    print(f"{sum(counts.values())} words, {len(counts)} forms, "
          f"{sum(1 for r in rows if r['known'])} with a gloss from another list; wrote {WORDS / 'forms.tsv'}")


# --- review -------------------------------------------------------------------

def reviewed():
    """words/review.tsv: one row per form as written: decision keep or drop (note: why), and for
    a kept form its word: part, german (the card's side), english, level. A row whose form starts
    with + is a word no single form gives, a separable verb whose particle comes later in the line
    (+auftreten: trete ... auf); its note starts with the places it is in ("SK 46: trete … auf")."""
    return read_tsv(WORDS / "review.tsv")


def extra_places(row):
    """The places an extra (+) row's note names: "SK 46, SK 47: ..." -> ["SK 46", "SK 47"]."""
    return re.findall(r"(?:SK \d+|GS [IV]+)", row["note"].split(":")[0])


def words():
    """{german: {part, english, level, count, first, forms}} of the kept words, in the order of
    the verses (where each is first)."""
    found = {r["form"]: r for r in read_tsv(WORDS / "forms.tsv")}
    order = {r["form"]: i for i, r in enumerate(read_tsv(WORDS / "forms.tsv"))}
    places = [p for p, _, _ in verses()]

    def first_of(r):
        if r["form"].startswith("+"):
            return min(places.index(p) for p in extra_places(r))
        return places.index(found[r["form"]]["first"])

    out = {}
    for r in sorted((r for r in reviewed() if r["decision"] == "keep"), key=first_of):
        extra = r["form"].startswith("+")
        w = out.setdefault(r["german"], {"part": r["part"], "english": r["english"], "level": r["level"],
                                         "count": 0, "first": places[first_of(r)], "forms": []})
        w["count"] += len(extra_places(r)) if extra else int(found[r["form"]]["count"])
        w["forms"].append(r["form"])
    return out


def check():
    found = {r["form"]: r for r in read_tsv(WORDS / "forms.tsv")}
    rows = reviewed()
    problems = []
    decided = collections.Counter(r["form"] for r in rows if not r["form"].startswith("+"))
    for form in found:
        if decided[form] != 1:
            problems.append(f"{form}: decided {decided[form]} times")
    for r in rows:
        if r["form"].startswith("+"):
            if not extra_places(r):
                problems.append(f"{r['form']}: an extra word's note must start with its places (SK 46: ...)")
        elif r["form"] not in found:
            problems.append(f"{r['form']}: not a form of the verses")
        if r["decision"] == "keep":
            if r["part"] not in KINDS:
                problems.append(f"{r['form']}: part {r['part']!r}")
            if not r["german"] or not r["english"]:
                problems.append(f"{r['form']}: no german or english")
            if not r["level"].isdigit() or int(r["level"]) not in LEVELS:
                problems.append(f"{r['form']}: level {r['level']!r}")
            english = r["english"]
            if re.search(r"[,;()/]", english) or english.startswith(("the ", "a ", "an ")) \
                    or len(english.split()) > 5:
                problems.append(f"{r['form']}: english {english!r} (one plain gloss, no article)")
            # The quizzes mix the kinds, so a verb says "to" (to work, beside die Arbeit, work),
            # unless it is a modal (können, can); nothing else does.
            if (r["part"] == "verb") != (english.startswith("to ") or english in MODALS):
                problems.append(f"{r['form']}: english {english!r} ({'a verb takes to' if r['part'] == 'verb' else 'to is for verbs'})")
            if r["part"] == "noun" and not re.match(r"(der|die|das) \S", r["german"]):
                problems.append(f"{r['form']}: noun without its article: {r['german']!r}")
        elif r["decision"] != "drop" or not r["note"]:
            problems.append(f"{r['form']}: decision {r['decision']!r} {r['note']!r}")
    # A word kept twice must be the same word: one part, one gloss, one level.
    by_german = collections.defaultdict(set)
    for r in rows:
        if r["decision"] == "keep":
            by_german[r["german"]].add((r["part"], r["english"], r["level"]))
    for german, kinds in by_german.items():
        if len(kinds) > 1:
            problems.append(f"{german}: kept as {sorted(kinds)}")
    # Each English gloss belongs to one word, or English -> German has two right answers.
    by_english = collections.defaultdict(set)
    for german, kinds in by_german.items():
        for _, english, _ in kinds:
            by_english[english.casefold()].add(german)
    for english, germans in sorted(by_english.items()):
        if len(germans) > 1:
            problems.append(f"gloss {english!r} for {', '.join(sorted(germans))}")
    print("\n".join(problems) or f"ok: {len(rows)} forms, {len(by_german)} words")
    return not problems


def levels():
    by_level = collections.defaultdict(list)
    for german, w in words().items():
        by_level[int(w["level"])].append((german, w))
    for n in sorted(by_level):
        items = by_level[n]
        print(f"\n{n} {LEVELS[n]}: {len(items)} words")
        print("  " + ", ".join(f"{g} ({w['english']})" for g, w in items))
    print(f"\n{sum(len(v) for v in by_level.values())} words")


# --- build --------------------------------------------------------------------

def text():
    """The verses as a quiz's text: each verse a heading paragraph and its lines in one paragraph,
    joined by " / " (the app joins a paragraph's lines into one)."""
    paragraphs = ["Rudolf Steiner: Anthroposophischer Seelenkalender (1912) und Grundsteinspruch (1923)"]
    for _, heading, lines in verses():
        paragraphs += [heading, " / ".join(lines)]
    return paragraphs


def sounds_tool():
    """tools/sounds/sounds.py, on the machine that made the sounds (its raw/ is git-ignored)."""
    if not (SOUNDS / "de/raw/sounds.tsv").exists():
        sys.exit("tools/sounds/de/raw/ is not here: build on the machine that made the sounds "
                 "(tools/sounds/README.md), or the quizzes would lose theirs")
    sys.path.insert(0, str(SOUNDS))
    import sounds  # noqa: E402
    return sounds


def make_cards(sounds, texts):
    """The card MP3s (tools/sounds `cards`) of those of texts that have a sound, made if need be."""
    import argparse
    keys = {r["text"]: r["key"] for r in read_tsv(SOUNDS / "de/texts.tsv")}
    every = {entry[1]: entry for entry in sounds.read_words("de", "all")}
    missing = [t for t in texts if t not in keys]
    if missing:
        print(f"{len(missing)} words not in tools/sounds/de/texts.tsv, so not spoken: {', '.join(missing[:8])}; "
              "run `tools/sounds/run.sh texts de`, `make de all` and this build again (README.md, Sounds)")
    sounds.cards(argparse.Namespace(list="de", words=[every[keys[t]] for t in texts if t in keys]))


def build():
    if not check():
        sys.exit("fix words/review.tsv first")
    sounds = sounds_tool()
    all_words = words()
    make_cards(sounds, list(all_words))
    paragraphs = text()
    for old in SAMPLES.glob("Steiner verses *.zip"):
        old.unlink()
    for n, name in LEVELS.items():
        items = [(g, w) for g, w in all_words.items() if int(w["level"]) == n]
        if not items:
            continue
        stem = f"Steiner verses {n} {name}"
        files, sound_credits = sounds.card_files("de", [g for g, _ in items])
        qzx = "".join(f"{g}{' !' + files[g][0] if g in files else ''}\n{w['english']}\n" for g, w in items)
        sounds_ = list(dict.fromkeys(files[g] for g, _ in items if g in files))
        credits = ("Words of Rudolf Steiner's Anthroposophischer Seelenkalender (1912) and Grundsteinspruch "
                   "(1923; both in the public domain), German texts from the Rudolf Steiner Archive "
                   "(rsarchive.org) and AnthroWiki (anthrowiki.at), in today's spelling. English glosses "
                   "written for this quiz (https://github.com/ehb54/android-apps, tools/verses).\n\n"
                   + sound_credits)
        with zipfile.ZipFile(SAMPLES / f"{stem}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for entry, data in sounds_ + [(f"{stem}.qzx", qzx.encode("utf-8")),
                                          (f"{stem}.txt", ("\n\n".join(paragraphs) + "\n").encode("utf-8")),
                                          ("CREDITS.txt", credits.encode("utf-8"))]:
                info = zipfile.ZipInfo(entry, date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data)
        spoken = sum(1 for g, _ in items if g in files)
        print(f"{stem}.zip: {len(items)} words, {spoken} spoken")


COMMANDS = {"forms": forms, "check": check, "levels": levels, "build": build,
            "text": lambda: print("\n\n".join(text()))}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    COMMANDS[sys.argv[1]]()
