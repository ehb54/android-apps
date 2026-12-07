# German reading quizzes

Questions and answers, all in German, on fairy tales, legends and myths from Project
Gutenberg's German books: reading practice with no translation. One folder per level, each
built into an online Quiz sample: a workbook in `apps/quiz/samples/` with one tab, and so one
quiz, per tale (or a few short legends that belong together).

| Folder | Workbook (group German, Reading) | Tales |
|---|---|---|
| `level1` | *German reading 1 Short tales* | Grimm: Der Fuchs und das Pferd, Rotkäppchen, Rumpelstilzchen, Die sieben Geißlein, Frau Holle, Der Froschkönig |
| `level2` | *German reading 2 Famous tales* | Grimm: Hänsel und Gretel, Hans im Glück, Schneewittchen, Die Bremer Stadtmusikanten, Aschenputtel, Das tapfere Schneiderlein |
| `level3` | *German reading 3 More tales* | Andersen: Tölpelhans, Das hässliche Entlein, Des Kaisers Nachtigall, Der standhafte Zinnsoldat; Bechstein: Die Goldmaria und die Pechmaria, Die sieben Raben; Grimm: Dornröschen |
| `level4` | *German reading 4 Legends* | Grimm's *Deutsche Sagen* (1816): Frau Holla; Friedrich Rotbart and Tannhäuser in their mountains; the kobold in the mill and the wild hunter Hackelberg; giants; the Mouse Tower of Bingen and the bell of Breslau; the children of Hameln |
| `level5` | *German reading 5 Myths* | Germanic myths in Rudolf Herzog's *Germaniens Götter* (1919): the gods' beginning, Thrym and the hammer, Baldur, the last battle |

- **Sources:** Gutenberg books in the public domain, so cards may quote them: 77905 *Deutsche
  Märchen gesammelt durch die Brüder Grimm* (1921 edition, the only German Grimm there), 63465
  *Ludwig Bechsteins Märchenbuch*, 19163 Andersen's *Märchen für Kinder* (a German translation),
  76558 Grimm's *Deutsche Sagen* (volume 1, 1816) and 56192 Herzog's *Germaniens Götter*. Of
  Herzog only the myth chapters are used: his preface and closing words are the nationalism of
  1919, not myth. `reading.py` fetches a book once into `cache/` (git-ignored).
- **Today's spelling:** the texts are read through the word lists' `oldspelling.tsv` and this
  folder's `spelling.tsv` (daß → dass, Thor → Tor, häßlich → hässlich, todt → tot), so cards
  are in today's spelling. A word still in old spelling in `read` gets a line in `spelling.tsv`;
  a third column limits a line to the books it names, where the old form is another word
  elsewhere (Grimm's legends' hohlen is holen, Herzog's is hollow), and `KEEP` in `reading.py`
  shields a word from the shared table in one book (Herzog writes the gate Tor already, so
  his Thor is the god).
- **`book.json`:** the workbook's name, `public` (cards may quote the text, so `check` does not
  point it out) and the tabs: a tab's name (its quiz's name in the app, at most 31 characters),
  and its text: a Gutenberg book, the line where the tale starts (`start`, its heading as the
  book prints it) and the line where it stops (`until`, the next heading), with `first`, the
  first words where the tale proper begins (Grimm's legends list their sources first). Several
  short tales make one tab as `parts`. `from` and `to` cover only some of the paragraphs.
- **Paragraphs:** the book's paragraphs, numbered from 1 for each tab; Grimm wrote paragraphs of
  up to 500 words, so a long one is numbered in pieces of about 100 words, at sentence ends.
  The numbers are for checking only and stay out of the workbook.
- **`NN.tsv`:** a tab's cards, as in `tools/steiner`: question, answer, and the paragraph(s) the
  answer comes from ("12" or "12, 14"). Lines starting with # are comments.
- **Names decide the group:** "German reading 1 Short tales.xlsx" puts its quizzes in German,
  Reading, 1 Short tales (`sampleGroup` in `shared/quiz`). File names stay in plain ASCII, since
  the app downloads them by name; the quizzes themselves have German names.
- **Numbered names:** the app lists a group's quizzes by name, so each name starts with its
  level and its place: *1.0 Nouns*, *1.0 Verbs* and *1.0 Adjectives & adverbs* are level 1's
  words (see Vocabulary), then its tales from easiest to hardest, each after its own new
  words: *1.1a Words*, *1.1b Der Fuchs und das Pferd*, *1.2a Words*, *1.2b Rotkäppchen*, to
  *1.6b Der Froschkönig*. A level of more than 9 tales numbers them with two digits (1.01b).
  `reading.py` refuses a name out of step (`number`), so a tale added in the middle of a level
  renumbers the ones after it.
- **The tale to read:** each workbook tab carries its tale in a third column, a paragraph a
  cell, which the app shows under *Read the text* on the quiz's page: each part's heading,
  then the paragraphs the tab covers, whole, in today's spelling (`text_of`; the cards' paragraph
  numbers count pieces, see Paragraphs).
- **`reading.py`:** `tabs`, `outline`, `read`, `check`, `review`, `build` (those of
  `tools/steiner/quiz.py`), `rank` and `lines`; run it without arguments for what they do.
- **After a change:** `reading.py check <level>`, `reading.py build`, then regenerate the
  catalog (the command is in `SampleCatalogTest`'s comment). A card whose question or answer
  changes starts again without its progress.

## From easy to hard

`reading.py rank` scores each tab's text, and the levels follow the score:

- **LIX** (Björnsson's Läsbarhetsindex, used for German too): words per sentence plus the per
  cent of words longer than six letters. Sentences end at . ! ? and :. Grimm's tales come to
  28 to 34, Andersen and Bechstein 35 to 45, the 1816 legends 36 to 61.
- **Rare words:** the per cent of words outside the 2000 commonest word forms of eight
  reference books (Grimm's tales and legends, Bechstein, Andersen, Hauff, Herzog; about 800,000
  words). Old and unusual words raise it: 9 to 14 for Grimm's tales, up to 30 for the myths.
  It also keeps out tales in dialect: *Der Hase und der Igel* and *Von dem Fischer un syner
  Fru*, in Low German, come to 47.
- **Length:** a point for every 1000 words.

The score is LIX + rare words + length. Level 1 is the tales scoring under 47 and shorter than
1500 words; level 2 the tales under 51 (Hänsel und Gretel scores 44 but is 2700 words long);
level 3 those from 54 to 61. Levels 4 and 5 are the legends and the myths, 57 to 74, harder on
the whole for their old words and long sentences (the legends) and their many names (the
myths). Within a level the tabs come in the order of their score; the myths come in the order
of their story. The score when the tabs were chosen:

| Score | Tab | Words | LIX | Rare % |
|---|---|---|---|---|
| 39.6 | 1 Der Fuchs und das Pferd | 459 | 29.1 | 10.0 |
| 39.9 | 1 Rotkäppchen | 999 | 28.5 | 10.4 |
| 41.3 | 1 Rumpelstilzchen | 1007 | 31.0 | 9.2 |
| 42.8 | 1 Die sieben Geißlein | 1002 | 28.1 | 13.7 |
| 45.3 | 1 Frau Holle | 1084 | 32.5 | 11.7 |
| 46.2 | 1 Der Froschkönig | 1283 | 34.1 | 10.8 |
| 44.2 | 2 Hänsel und Gretel | 2673 | 29.3 | 12.3 |
| 47.1 | 2 Hans im Glück | 1885 | 31.4 | 13.8 |
| 47.5 | 2 Schneewittchen | 2838 | 32.9 | 11.7 |
| 48.8 | 2 Die Bremer Stadtmusikanten | 1188 | 34.0 | 13.6 |
| 50.0 | 2 Aschenputtel | 2414 | 33.4 | 14.1 |
| 50.3 | 2 Das tapfere Schneiderlein | 2991 | 33.8 | 13.6 |
| 54.6 | 3 Tölpelhans | 1138 | 36.2 | 17.3 |
| 54.7 | 3 Die Goldmaria und die Pechmaria | 1018 | 37.5 | 16.2 |
| 54.9 | 3 Dornröschen | 1216 | 40.9 | 12.7 |
| 55.6 | 3 Das hässliche Entlein | 3138 | 35.1 | 17.4 |
| 57.4 | 3 Des Kaisers Nachtigall | 2805 | 38.7 | 15.9 |
| 60.4 | 3 Die sieben Raben | 1406 | 44.7 | 14.4 |
| 60.7 | 3 Der standhafte Zinnsoldat | 1475 | 41.4 | 17.8 |
| 56.9 | 4 Frau Holla | 483 | 36.3 | 20.1 |
| 58.0 | 4 Rotbart und Tannhäuser | 600 | 39.9 | 17.5 |
| 63.2 | 4 Kobold und wilder Jäger | 1121 | 45.2 | 16.9 |
| 64.4 | 4 Riesen | 583 | 45.3 | 18.5 |
| 65.5 | 4 Mäuseturm und Glockenguss | 513 | 42.9 | 22.0 |
| 70.0 | 4 Die Kinder zu Hameln | 614 | 43.5 | 25.9 |
| 73.8 | 5 Der Götter Erscheinen | 1989 | 42.2 | 29.6 |
| 62.5 | 5 Thrym und der Hammer | 1571 | 36.3 | 24.6 |
| 65.7 | 5 Um Baldur | 3885 | 37.2 | 24.6 |
| 67.4 | 5 Der letzte Kampf | 2793 | 36.5 | 28.1 |

A new tale goes where its score puts it. To find one, `reading.py lines <book> <pattern>` gives
the lines of a book that match, with the heading to use as `start`.

## Writing cards

The rules of `tools/steiner/README.md` hold (Pick and Match draw the wrong answers from the
same tab; one answer per question; no answer also right for another question of the tab;
answers alike in form), with these for German. The quizzes are also played in **Type**, where
the answer is typed whole, so an answer must be what a reader would type.

1. **Everything in German.** No English anywhere. The questions are plainer than the tale: at
   level 1 short sentences and everyday words, for someone in their first year of German; from
   level 3 they may be as rich as the text. Use the tale's names for its people and things
   (Rotkäppchen, die Müllerstochter, der Königssohn, die Geiß).
2. **Three kinds of card**, mixed, in the order of the tale:
   - **Fragen zum Text**, most of the cards: wer, was, wo, wohin, wann, wie, wie viele, womit,
     warum. "Warum" gets a short answer too: "aus Neid", "aus Faulheit", rather than a whole
     clause.
   - **Lückentext**, about one card in five: a sentence of the tale, cut short if need be, in
     »…« with "…" where the answer was: »Ei, Großmutter, was hast du für große …!« → Ohren.
     Take what is worth knowing by heart: rhymes and sayings the tale repeats, the turning
     points, the last sentence. The answer is just what fills the gap, as the tale has it.
   - **Wörter**, at most one card in six, for an old or unusual word that matters to the tale,
     explained in plain German: "Was ist eine Geiß?" → "eine Ziege". Or the other way: "Wie
     heißt das Kleidungsstück, das Rotkäppchen immer trägt?" → "ein Käppchen von rotem Samt".
3. **Short answers:** a word or a phrase, up to about six words and 60 characters, no full
   stop, no ja or nein. Nouns keep their capitals; a noun answer carries its article, which
   teaches the gender ("der Wolf", "die Großmutter", "ein Stück Kuchen und eine Flasche Wein").
   Ask so the answer is in the nominative (wer or was is the subject: "Wer wird zuerst
   gefressen?" → "die Großmutter"), since "wem" or "wen" would show in the form of the answer
   which choice is right. Places as a phrase ("im Wald", "unter drei großen Eichbäumen") are a
   kind of their own; numbers in words up to twelve ("sieben"). No optional words that a typist
   would leave out: "der Wolf", not "der böse Wolf", unless the question asks which.
4. **Ask what the tale says**, not what other versions or films add: Grimm's dwarfs have no
   names, and Rotkäppchen's wolf is cut open by the hunter, not by a woodcutter.
5. **A question stands alone:** it names the people as the tale does, not "er" or "sie"; one
   clear answer; up to about 120 characters, at most 160 (a Lückentext too).
6. **Each answer once in a tab**, and none that is also right for another question of the tab.
   The main figures (Rotkäppchen, der Wolf, die Hexe) are the answer to many questions: ask each
   of them once, and ask the other facts from the other side.
7. **How many:** about one card for every 40 words at level 1 (Rotkäppchen, 1000 words: some
   25 cards), one for every 50 to 60 at levels 2 and 3, one for every 30 to 40 in the short
   legends of level 4, one for every 70 to 90 in the myths; at least 12 in a tab, at most about
   45. Cover the whole tale: who, what, where, the order of events, numbers, the sayings and
   rhymes, how it ends.

## Checking cards

As in `tools/steiner`: every level is read against the text by someone other than its writer,
with `reading.py review <level> <tab>`, which prints each paragraph with its cards, correcting
the `.tsv` files in place. For each card: is it true to the tale (who, what, the order, the
number)? Does it have one answer, not given away by the question? Is any other answer of the tab
also right for it (print the tab's answers as a list and go through every question)? Is the
German correct and natural, the question plain enough for the level, the answer in the
nominative and typeable? Then coverage: a turning point without a card gets one. Rerun
`reading.py check`.

## Vocabulary

German → English words to learn before reading, a workbook per level next to its reading
quizzes: *German reading 1 Short tales words* has the tabs *1.0 Nouns*, *1.0 Verbs* and *1.0
Adjectives & adverbs*, the level's words all at once, and *1.1a Words* to *1.6a Words*, the
same words a tale at a time, all kinds in one quiz, each listed before its tale (*1.1b Der
Fuchs und das Pferd*). It sits in the same group as *German reading 1 Short tales*. Each list
holds only words no earlier list has. Within a tab the words come in the order the tales first
use them, so the first cards are the first tale's. Numbers are left out, and names, pronouns,
articles, prepositions and conjunctions.

- **Which words:** every noun, verb, adjective and adverb of a level's tales and its cards. A
  word joins the list of the first level where it is in a question or an answer, or has
  occurred twice in the tales so far; a word met once is left to the reader until it comes
  back. Reviewed, that makes 2,578 words: 508, 740, 570, 257 and 503 for levels 1 to 5. A
  tale's list takes a word by the same rule, tale by tale, so a level's tale lists hold the
  words of its three lists. On a tale's list a verb's English starts with "to" (`to work`,
  next to `die Arbeit`, work), unless it is a modal (können, can).
- **`vocab.py`** (run it without arguments for its commands) and the folder `words/`:
  `counts.tsv` (`vocab.py count`: every content word with its count per level, the tales
  where it is first read, read the second time and first in a card, the forms seen and an
  example sentence; tagged by spaCy's `de_core_news_md` as in `tools/wordlists`, which
  `count` needs: the versions are in `tools/wordlists/Dockerfile`), `lemmas.tsv` (lemmas the
  tagger gets wrong, after the word lists' own `lemmas.tsv`) and `review.tsv`, every decision,
  which is the source of truth. A strong verb's past often comes back from the tagger as its
  own lemma (fing, rief); `count` maps it to its verb through the forms in the word lists'
  reviewed verbs.
- **After a change of the tales or cards:** `vocab.py count`, `vocab.py pending <dir>` for the
  words still to review (as batches, with the word lists' German and English filled in where
  they have the word), review them, `vocab.py merge <files>`, `vocab.py lists` until no gloss
  is used twice, `vocab.py build`, then regenerate the catalog.

### Reviewing words

The input is a batch from `pending`: lemma, kind (the tagger's part of speech), the level whose
list it joins, its count, the forms seen, an example from the tales, and the German side and
English of the word lists' review where they have the word (`from` names the list). Write one
row per input row, in the same order, with the header
`lemma	kind	decision	part	german	english	note` (tabs between columns), lemma and kind
copied unchanged; `vocab.py check <file>` checks it.

- **`decision`:** `keep`, or `drop` with the reason in `note`: `name` (people, places, a tale's
  figures known by name: Rumpelstilzchen, Hänsel, Odin, Thor, Walhall; but keep common nouns
  that are figures, der Wolf, die Hexe); `number` (vier, vierter, erste, zweimal, the numbers
  and ordinals); `function word` (pronouns, articles, prepositions, conjunctions,
  interjections such as ach or ei, tagged as something else); `tagger artifact` (not a word,
  or a word that cannot be told from its forms and example); `dialect`.
- **`part`:** `noun`, `verb`, `adj` or `adv`, as a dictionary lists the word: an adjective
  also used as an adverb (schnell, laut) is `adj`. A participle used as an adjective is `adj`
  when dictionaries list it so (verwunschen, bekannt), otherwise its verb (`verb`, the
  infinitive). Adjectives and adverbs share a tab, so this only moves a word between nouns,
  verbs and the rest.
- **`german`:** the card's German side. Nouns with the article of the sense the tales use, in
  the nominative singular (`der Wolf`; `die Leute` for a noun with no singular; a noun made
  from an adjective as dictionaries list it, `der Alte`). Diminutives the tales use as words of
  their own are nouns too (`das Männchen`, `das Geißlein`). Verbs in the infinitive, separable
  ones whole (`anfangen`), with `sich ` when the tales use them reflexively (`sich freuen`).
  Adjectives and adverbs in their base form (`klein`, not kleine or kleiner). When the
  tagger's lemma is wrong but the word is clear from the forms and the example (schaeltn,
  forms schalt: `schelten`), write the right word and note `lemma`; if that word is already on
  a list, the build keeps it once. Today's spelling throughout.
- **`english`:** one short gloss for the sense the tales use, as in the word lists: 1 to 4
  words, lowercase unless English capitalizes it, no article for nouns, no "to" for verbs, no
  commas, brackets or slashes, since a typed answer must be typed whole. Adjectives get an
  adjective (`quick`), adverbs an adverb (`soon`). Each English gloss must belong to one word
  only among the nouns, the verbs, and the adjectives and adverbs, over all five levels, or the
  English → German card has two right answers: pick a distinct accurate word (Pferd horse, Ross
  steed, Gaul nag; jetzt now, nun well now). A tale's list mixes the kinds, so there a noun's
  gloss must also differ from an adjective's (das Silber silver, silbern made of silver); a
  verb's differs by its "to". The word lists' English is reviewed, so keep it unless it is the
  wrong sense for the tales.
