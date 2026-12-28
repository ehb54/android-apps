"""Vocabulary for the German reading quizzes: German → English cards for the nouns, verbs,
adjectives and adverbs that a level's tales and questions use and no earlier level's list has,
a workbook per level ("German reading 1 Short tales words.xlsx"), to learn before reading: its
nouns, verbs and adjectives & adverbs ("1.0 Nouns"), and each tale's new words in one quiz
("1.1a Words", before the tale, "1.1b Der Fuchs und das Pferd").

  vocab.py count                  words/counts.tsv: every such word of every level, with its
                                  count per level and its tales (needs spaCy, see README.md)
  vocab.py pending <dir> [batch]  the words the lists take that words/review.tsv has not decided,
                                  as review batches <dir>/words-NN.tsv, with the word lists' glosses
  vocab.py check <file>           checks a reviewed batch
  vocab.py merge <file>...        adds reviewed batches to words/review.tsv, checking each row
  vocab.py lists                  what each level's and tale's list holds, and glosses used twice
  vocab.py build                  the workbooks, in apps/quiz/samples (then regenerate the catalog)

A word joins the list of the first level where it is in a question or an answer, or where it has
occurred twice in the tales so far (a word met once is left to the reader until it comes back),
and so to the list of a tale. README.md says how the cards are reviewed."""
import collections
import csv
import itertools
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import reading  # noqa: E402
import quiz  # noqa: E402

WORDS = HERE / "words"
WORDLISTS = HERE.parent / "wordlists"
LEVELS = sorted(p.parent.name for p in HERE.glob("level*/book.json"))
# The reviewed word lists whose glosses a new word starts from, the closest to the tales first.
GLOSSES = ["fairytales", "children", "core", "goethe", "history"]
KINDS = ["noun", "verb", "adj", "adv"]
TAG_KIND = {"NN": "noun", "ADJA": "adj", "ADJD": "adj", "ADV": "adv", "PWAV": "adv"}
TABS = {"noun": "nouns", "verb": "verbs", "adj": "adjectives & adverbs", "adv": "adjectives & adverbs"}
EXAMPLE = 160       # characters: a longer sentence is cut at a word near this
# English verbs with no infinitive: können is "can" on a tale's list, not "to can".
MODALS = {"can", "could", "may", "might", "must", "ought", "shall", "should", "will", "would"}


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def write_tsv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fields, delimiter="\t", quoting=csv.QUOTE_NONE, lineterminator="\n",
                             extrasaction="ignore")
        out.writeheader()
        out.writerows(rows)


# --- count -------------------------------------------------------------------

def known_verbs():
    """The verbs the word lists reviewed, and the forms that lead to each: the third person
    present and past and their other persons, the imperative and the participle, without the
    particle (fing -> fangen, so "fing ... an" is anfangen)."""
    verbs, forms = set(), {}
    for name in GLOSSES:
        for row in read_tsv(WORDLISTS / name / "verb-review.tsv"):
            if row["decision"] != "keep":
                continue
            lemma = row["lemma"]
            verbs.add(lemma)
            parts = [p.split() for p in row["forms"].split(", ")]
            if len(parts) != 3 or not all(parts):
                continue
            present, past, perfect = parts
            particle = present[-1] if len(present) > 1 and present[-1] != "sich" else ""
            base = lemma[len(particle):] if particle and lemma.startswith(particle) else lemma
            p3, s3 = present[0], past[0]
            found = {p3, s3, perfect[-1], s3 + ("n" if s3.endswith("e") else "en"),
                     s3 + ("st" if s3.endswith("e") else "st"), s3 + "t",
                     (p3[:-1] + "st") if p3.endswith("t") and not p3.endswith("et") else p3}
            if p3.endswith("t") and re.search(r"i", p3) and not re.search(r"i", base[:-2]):
                found.add(p3[:-1])                      # sieht -> sieh, nimmt -> nimm
            found.add(re.sub(r"e?n$", "", base))           # lauf, trag
            for form in found:
                forms.setdefault(form, base)
            forms.setdefault(perfect[-1], lemma)
    return verbs, forms


def lemma_fixes():
    """Lemmas the tagger gets wrong: the word lists' shared lemmas.tsv, then this folder's own."""
    fixes = {r["found"]: r["lemma"] for r in read_tsv(WORDLISTS / "lemmas.tsv")}
    fixes.update({r["found"]: r["lemma"] for r in read_tsv(WORDS / "lemmas.tsv")})
    return fixes


def tag(nlp, texts, verbs, forms, fixes):
    """(lemma, kind, form, sentence) for each content word of the texts."""
    for doc in nlp.pipe(texts):
        for sentence in doc.sents:
            particles = {t.head.i: t.lower_ for t in sentence
                         if t.dep_ == "svp" and t.head.pos_ in ("VERB", "AUX") and t.is_alpha}
            for t in sentence:
                if not t.is_alpha:
                    continue
                if t.pos_ in ("VERB", "AUX") and t.tag_.startswith("V"):
                    base = t.lemma_.lower()
                    if t.tag_ == "VVIZU" and base == t.lower_:
                        base = re.sub(r"^(.+?)zu(?=..)", r"\1", base, count=1)
                    base = fixes.get(base, base)
                    if base not in verbs and t.lower_ in forms:
                        base = forms[t.lower_]
                    lemma = particles.get(t.i, "") + base
                    lemma = fixes.get(lemma, lemma)
                    if re.fullmatch(r"[a-zäöüß]+n", lemma):
                        yield lemma, "verb", t.text, sentence.text
                elif t.tag_ in TAG_KIND:
                    kind = TAG_KIND[t.tag_]
                    lemma = t.lemma_ if kind == "noun" else t.lemma_.lower()
                    lemma = fixes.get(lemma, lemma)
                    if kind == "noun" and not re.fullmatch(r"[A-ZÄÖÜ][a-zäöüß]+", lemma):
                        continue
                    if kind != "noun" and not re.fullmatch(r"[a-zäöüß]+", lemma):
                        continue
                    yield lemma, kind, t.text, sentence.text


def count():
    import spacy
    nlp = spacy.load("de_core_news_md", disable=["ner"])
    verbs, forms = known_verbs()
    fixes = lemma_fixes()
    seen = {}
    for level in LEVELS:
        data = quiz.book(level)
        for tab in data["tabs"]:
            paragraphs = reading.page(data, tab).paragraphs
            text = [paragraphs[n - 1] for n in quiz.covered(data, tab)]
            cards = [side for card in quiz.cards(data, tab) for side in card[:2]]
            for source, texts in (("text", text), ("card", cards)):
                for lemma, kind, form, sentence in tag(nlp, texts, verbs, forms, fixes):
                    here = f"{level}/{tab['id']}"
                    row = seen.setdefault((lemma, kind), {
                        "lemma": lemma, "kind": kind, "first": here, "second": "", "card": "",
                        "forms": collections.Counter(), "example": "",
                        **{level: 0 for level in LEVELS}})
                    if source == "text":
                        row[level] += 1
                        if not row["second"] and sum(row[level] for level in LEVELS) == 2:
                            row["second"] = here
                        if not row["example"] or len(row["example"]) > EXAMPLE >= len(sentence):
                            row["example"] = sentence
                    elif not row["card"]:
                        row["card"] = here
                        row["example"] = row["example"] or sentence
                    row["forms"][form] += 1
    rows = sorted(seen.values(), key=lambda r: (r["first"], -sum(r[level] for level in LEVELS), r["lemma"]))
    for row in rows:
        row["forms"] = "; ".join(f for f, _ in row["forms"].most_common(4))
        row["example"] = shorten(re.sub(r"\s+", " ", row["example"]).strip())
    write_tsv(WORDS / "counts.tsv", rows, ["lemma", "kind", "first", "second", "card", *LEVELS, "forms", "example"])
    print(f"{len(rows)} words -> {WORDS / 'counts.tsv'}")


def shorten(sentence):
    if len(sentence) <= EXAMPLE:
        return sentence
    return sentence[:sentence.rfind(" ", 0, EXAMPLE)] + " …"


# --- which level's list a word joins --------------------------------------------

def level_of(row):
    """The first level whose list takes the word: where it is in a card, or has occurred twice."""
    total = 0
    for level in LEVELS:
        total += int(row[level])
        if total >= 2 or row["card"].startswith(level + "/"):
            return level
    return None


def tale_of(row):
    """The tale whose list takes the word ("level1/02"), in the level that takes it: where it is
    first in a card, or is read the second time."""
    return min(tale for tale in (row["second"], row["card"]) if tale)


def counted():
    """The counted words a list takes, each with the level and the tale it joins."""
    rows = []
    for row in read_tsv(WORDS / "counts.tsv"):
        row["level"] = level_of(row)
        if row["level"]:
            row["tale"] = tale_of(row)
            assert row["tale"].startswith(row["level"] + "/"), f"{row['lemma']}: {row['tale']}"
            rows.append(row)
    return rows


# --- review --------------------------------------------------------------------

REVIEW_FIELDS = ["lemma", "kind", "decision", "part", "german", "english", "note"]
BATCH_FIELDS = ["lemma", "kind", "level", "count", "forms", "example", "german", "english", "from"]


def glosses():
    """(lemma, kind) -> (German side, English, list) from the reviewed word lists."""
    found = {}
    for name in reversed(GLOSSES):          # the first list named wins
        for row in read_tsv(WORDLISTS / name / "review.tsv"):
            if row["decision"] == "keep":
                found[(row["lemma"], "noun")] = (f"{row['article']} {row['lemma']}", row["english"], name)
        for row in read_tsv(WORDLISTS / name / "verb-review.tsv"):
            if row["decision"] == "keep":
                found[(row["lemma"], "verb")] = (row["infinitive"], row["english"], name)
    return found


def reviewed():
    path = WORDS / "review.tsv"
    return {(r["lemma"], r["kind"]): r for r in read_tsv(path)} if path.exists() else {}


def pending(outdir, batch=250):
    """Review batches of the words not yet decided: nouns, then verbs, then the rest, each by
    level and most frequent first, so a batch holds words of one part of speech."""
    done, hints = reviewed(), glosses()
    rows = [r for r in counted() if (r["lemma"], r["kind"]) not in done]
    order = {"noun": 0, "verb": 1, "adj": 2, "adv": 2}
    rows.sort(key=lambda r: (order[r["kind"]], r["level"], -sum(int(r[level]) for level in LEVELS)))
    for row in rows:
        row["count"] = sum(int(row[level]) for level in LEVELS)
        row["german"], row["english"], row["from"] = hints.get((row["lemma"], row["kind"]), ("", "", ""))
    Path(outdir).mkdir(parents=True, exist_ok=True)
    batches = []
    for _, group in itertools.groupby(rows, key=lambda r: order[r["kind"]]):
        group = list(group)
        size = -(-len(group) // -(-len(group) // batch))        # even batches of at most `batch`
        batches += [group[i:i + size] for i in range(0, len(group), size)]
    for n, rows in enumerate(batches, 1):
        write_tsv(Path(outdir) / f"words-{n:02}.tsv", rows, BATCH_FIELDS)
    print(f"{sum(map(len, batches))} words in {len(batches)} batches -> {outdir}")


ENGLISH = re.compile(r"[A-Za-z][A-Za-z' -]*[A-Za-z.]|[A-Za-z]")
GERMAN = {
    "noun": re.compile(r"(der|die|das) [A-ZÄÖÜ][a-zäöüß]+(-[A-ZÄÖÜ][a-zäöüß]+)*"),
    "verb": re.compile(r"(sich )?([a-zäöüß]+ )?[a-zäöüß]+n"),  # übrig bleiben
    "adj": re.compile(r"[a-zäöüß]+"),
    "adv": re.compile(r"[a-zäöüß]+( [a-zäöüß]+)?"),
}


def check_row(row):
    """What is wrong with a reviewed row, or None."""
    if row["decision"] == "drop":
        return None if row["note"] else "a drop needs a reason in note"
    if row["decision"] != "keep":
        return "decision must be keep or drop"
    if row["part"] not in KINDS:
        return f"part must be one of {', '.join(KINDS)}"
    if not GERMAN[row["part"]].fullmatch(row["german"]):
        return f"german does not look like a {row['part']}: {row['german']!r}"
    english = row["english"]
    if not ENGLISH.fullmatch(english) or len(english.split()) > 4:
        return f"english must be 1-4 words, letters only: {english!r}"
    if row["part"] == "verb" and english.startswith("to "):
        return "verbs without 'to'"
    if row["part"] == "noun" and re.match(r"(the|a|an) ", english):
        return "nouns without an article"
    return None


def check_file(path):
    rows = read_tsv(path)
    if not rows or list(rows[0]) != REVIEW_FIELDS:
        sys.exit(f"{path}: the header must be {chr(9).join(REVIEW_FIELDS)}")
    known = {(r["lemma"], r["kind"]) for r in read_tsv(WORDS / "counts.tsv")}
    problems = []
    for n, row in enumerate(rows, 2):
        if (row["lemma"], row["kind"]) not in known:
            problems.append(f"{path}:{n}: {row['lemma']} ({row['kind']}) is not in counts.tsv")
        elif problem := check_row(row):
            problems.append(f"{path}:{n}: {row['lemma']}: {problem}")
    return rows, problems


def merge(files):
    done = reviewed()
    for path in files:
        rows, problems = check_file(path)
        if problems:
            sys.exit("\n".join(problems))
        for row in rows:
            done[(row["lemma"], row["kind"])] = row
        print(f"{path}: {len(rows)} rows")
    write_tsv(WORDS / "review.tsv", sorted(done.values(), key=lambda r: (r["lemma"].lower(), r["kind"])),
              REVIEW_FIELDS)


# --- lists and build --------------------------------------------------------------

def lists():
    """Each level's cards by tab: the kept words in the order the tales first use them, a word
    on the list of the first level that takes it (a fixed lemma can meet its word again); and
    each tale's cards ("level1/02"), all kinds in one list, a verb's English with "to"
    (unless it is a modal), so a noun and a verb can share a word ("die Arbeit", "arbeiten")."""
    done = reviewed()
    out = {level: {tab: [] for tab in dict.fromkeys(TABS.values())} for level in LEVELS}
    tales = collections.defaultdict(list)
    seen, undecided = set(), 0
    for row in sorted(counted(), key=lambda r: (r["level"], r["first"], -sum(int(r[level]) for level in LEVELS))):
        review = done.get((row["lemma"], row["kind"]))
        if not review:
            undecided += 1
            continue
        tab = TABS.get(review["part"])
        if review["decision"] != "keep" or (tab, review["german"]) in seen:
            continue
        seen.add((tab, review["german"]))
        out[row["level"]][tab].append((review["german"], review["english"]))
        to = "to " if review["part"] == "verb" and review["english"].split()[0] not in MODALS else ""
        tales[row["tale"]].append((review["german"], to + review["english"]))
    return out, tales, undecided


def repeated(out):
    """English glosses given to two words of one tab kind, over all levels."""
    by_tab = collections.defaultdict(lambda: collections.defaultdict(list))
    for level, tabs in out.items():
        for tab, cards in tabs.items():
            for german, english in cards:
                by_tab[tab][english.lower()].append(f"{german} ({level[-1]})")
    return {(tab, english): words for tab, glosses in by_tab.items()
            for english, words in glosses.items() if len(words) > 1}


def repeated_in_tales(tales):
    """English glosses, or German words, given to two cards of one tale's list."""
    found = {}
    for tale, cards in tales.items():
        for side in (0, 1):
            by = collections.defaultdict(list)
            for card in cards:
                by[card[side].lower()].append(card[1 - side])
            found.update({(tale, text): others for text, others in by.items() if len(others) > 1})
    return found


def show_lists():
    out, tales, undecided = lists()
    for level, tabs in out.items():
        print(level, ", ".join(f"{len(cards)} {tab}" for tab, cards in tabs.items()),
              "| tales:", ", ".join(str(len(cards)) for tale, cards in sorted(tales.items()) if tale.startswith(level + "/")))
    for (tab, english), words in sorted(repeated(out).items()):
        print(f"repeated in {tab}: {english}: {', '.join(words)}")
    for (tale, text), others in sorted(repeated_in_tales(tales).items()):
        print(f"repeated in {tale}: {text}: {', '.join(others)}")
    if undecided:
        print(f"{undecided} words not reviewed yet: run pending")


def title(level):
    return quiz.book(level)["file"].removesuffix(".xlsx") + " words.xlsx"


def build():
    out, tales, undecided = lists()
    if undecided or repeated(out) or repeated_in_tales(tales):
        show_lists()
        sys.exit("review every word and give each a gloss of its own first")
    for level, tabs in out.items():
        # In the app's list (reading.number): "1.0 Nouns" before the level's tales, and "1.1a
        # Words" before the tale "1.1b Der Fuchs und das Pferd".
        sheets = [(f"{reading.number(level, 0)} {tab.capitalize()}", cards) for tab, cards in tabs.items() if cards]
        for place, tab in enumerate(quiz.book(level)["tabs"], 1):
            sheets.append((f"{reading.number(level, place)}a Words", tales[f"{level}/{tab['id']}"]))
        quiz.workbook(quiz.SAMPLES / title(level), sheets)


if __name__ == "__main__":
    command, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if command == "count":
        count()
    elif command == "pending":
        pending(args[0], *(int(a) for a in args[1:]))
    elif command == "check":
        for path in args:
            _, problems = check_file(path)
            print("\n".join(problems) or f"{path}: fine")
    elif command == "merge":
        merge(args)
    elif command == "lists":
        show_lists()
    elif command == "build":
        build()
    else:
        sys.exit(__doc__)
