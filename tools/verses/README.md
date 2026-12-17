# The German words of Steiner's verses

German → English quizzes of every word of Rudolf Steiner's *Anthroposophischer Seelenkalender*
(1912; the 52 weekly verses from Easter) and *Grundsteinspruch* (Christmas 1923, in both
versions), for reading them in German. Eight quizzes, from the commonest words to Steiner's own
compounds, in the group German, Steiner verses (`sampleGroup` in `shared/quiz`):

| Quiz (`apps/quiz/samples/Steiner verses N <name>.zip`) | Words |
|---|---|
| 1 Basic words | the small words (in, aus, wenn, dass) and words a first-year reader knows |
| 2 Common words | |
| 3 Less common words | |
| 4 Uncommon words | |
| 5 Rare words | rare and old words, and words of Steiner's own (kraften, erwesen) |
| 6 World compounds | compounds no general text has, beginning with world, space, time or heaven (die Weltenweiten, die Raumesfernen) |
| 7 Soul compounds | the same with soul, spirit, man, the senses or the self (die Seelentiefen, das Geist-Erinnern) |
| 8 Other compounds | the rest (die Herbstesstimmung, die Gedankenmacht) |

`verses.py levels` lists each quiz's words. eb asked for them on 2026-12-16 ("a quiz of all the
german in steiners calendar of the soul and the foundation stone meditation. perhaps group into
subquizzes from easier to harder words"), with sounds for every word. Pictures were left out.

- **Every card** is the word as a dictionary gives it, then a short English gloss: `die
  Seelentiefen` → `soul depths`, `sprechen` → `to speak`. Each German word is spoken after the
  answer (`tools/sounds`; the quiz's settings can play it by itself).
- **The text to read:** each quiz carries all the verses (*Read the text* on its page): a heading
  per week or part, then the verse in one paragraph with its lines joined by " / ", since the
  app joins a paragraph's lines.
- **Sources** (both texts are in the public domain: Steiner died in 1925; the Seelenkalender
  appeared in 1912, the Grundsteinspruch in the Nachrichtenblatt in January 1924):
  `seelenkalender.txt`, the German verses of the Rudolf Steiner Archive's Calendar of the Soul
  pages (`rsarchive.org/COTS`), and `grundstein.txt`, AnthroWiki's two columns
  (`anthrowiki.at/Grundsteinspruch`): the verse as spoken at the Christmas Conference, with its
  Latin lines and the names of the hierarchies, and as Steiner printed it on 13 January 1924, with
  German in their place. Both in today's spelling; each file's head says what was changed. The
  English translations of both are under copyright and were not used: the glosses are written
  fresh.

## Which words

Every word of both texts (2,019 in 756 forms), but not articles, pronouns (sich, mir, selbst,
selber), names (Christus) or the Latin lines and the hierarchies' Greek names. Prepositions and
conjunctions are kept, as part `small`, since the verses lean on them; the reading lists
(`tools/reading`) leave them out. That makes 555 words: 286 nouns, 170 verbs, 64 adjectives,
17 adverbs, 18 small words.

- **`words/forms.tsv`** (`verses.py forms`): every form as written, with its count, where it is
  first (`SK 7` is week 7, `GS II` part II of the Grundsteinspruch), a line it is in, and the
  glosses the reading lists and word lists have for it. A form keeps its capital, since a line's
  first word has one: *Denken* (the noun) is not *denken*.
- **`words/review.tsv`**, the source of truth: one row per form, `keep` with its word (part,
  german, english, level) or `drop` with why. A row whose form starts with `+` is a separable verb
  whose particle comes later in the line, whose note names where (`+auftreten`, "SK 46: trete …
  auf"). A form that is two words in different lines goes to the one it is most often, and the
  other gets a `+` row (*trete … ein* is eintreten, *trete … auf* is auftreten).
- **German side**, as in `tools/reading/README.md` (Reviewing words): nouns with their article,
  verbs in the infinitive, `sich` where the verses use them so, adjectives in their base form.
  Steiner's old forms go to today's word (drohet → drohen, lebest → leben, verlieh'n →
  verleihen); a noun made from a verb is a noun where the verses use it so (das Denken, das
  Schauen) and the verb where they use that. Compounds keep the number the verses use (die
  Seelentiefen, die Weltgedanken); short forms go to the full word (Ost → der Osten,
  Weltschöpfer-Sein → das Weltenschöpfer-Sein).
- **English side:** one short gloss for the sense the verse uses, no commas or brackets, since a
  typed answer is typed whole. A quiz mixes nouns, verbs and the rest, so a verb says `to` (to
  work, beside die Arbeit, work), except the modals (müssen must, können can, mögen may, sollen
  shall). Each gloss belongs to one word only, or English → German would have two right answers:
  das Wesen essence, das Sein being, das Dasein existence; sich einen to become one, vereinen to
  unite, verbinden to connect, binden to bind. Pick an English word whose everyday sense is the
  verse's: self-awareness, not self-consciousness (shyness); seed, not germ (a microbe).
- **`verses.py check`** checks the review: every form decided once, every kept word given the
  same part, gloss and level wherever it is kept, no gloss used twice, verbs with `to`.
- **Read twice:** as in `tools/reading`, someone other than the writer read every word against
  its lines. That found five verbs the verses use only with `sich` (sich dämpfen, sich klären),
  a dozen glosses misleading in today's English or too close to another word's (einst one day,
  einstens in days to come), and some twenty levels. A change of the words gets the same reading.

## From easy to hard

Levels 1 to 5 go by how common a word is in the general word list's books
(`tools/wordlists/core`: 365 books, 22 million words), per million words: 250 and more, 60 to 250,
15 to 60, 4 to 15, under 4. A noun made from a verb counts as its verb (the tagger files
*Denken* under *denken*). The counts have no adjectives, adverbs or small words, so those were
placed by judgment; so were *das Ich* (2) and *das Selbst* (3), rare as nouns but plain to a
learner, and some twenty words a second reader moved: words today's German has far more often
than the old books (vertrauen, prägen, fließen, mitnehmen) and the reverse (die Kunde, tidings,
counted with der Kunde, the customer). Compounds the books have at least once a million words go by their count too
(die Menschenseele, das Spiegelbild: 4); the rest, 182 of them, are levels 6 to 8 by their first
part. Within a quiz the words come in the order the verses first use them.

## Steps

1. `verses.py check`, after any change of `words/review.tsv` (and `verses.py forms` after a change
   of the texts, then decide the new forms).
2. `verses.py build` writes the eight zips. It needs the sounds (`tools/sounds/de/raw/`, git-ignored,
   on the machine that made them) and stops without them, so the quizzes never lose theirs.
3. A new German word has no sound yet: `tools/sounds/run.sh texts de`, then `tools/sounds/run.sh
   make de all` (it makes only texts without a sound, with every voice, and picks the one Whisper
   is surest of), then `verses.py build` again, which makes the words' card MP3s.
4. Regenerate the catalog (the command is in `SampleCatalogTest`'s comment). A card whose German
   or English changes starts again without its progress.
