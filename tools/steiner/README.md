# Quizzes on Rudolf Steiner's books and lectures

Questions and answers, in English, one folder per volume of the complete edition
(`ga004`), each built into an online Quiz sample: a workbook in `apps/quiz/samples/`
with one tab, and so one quiz, per lecture, chapter or part of a long chapter.

| Folder | Volume |
|---|---|
| `ga004` | *The Philosophy of Freedom* |
| `ga008` | *Christianity as Mystical Fact* |
| `ga009` | *Theosophy* |
| `ga010` | *Knowledge of the Higher Worlds and Its Attainment* |
| `ga011` | *Cosmic Memory* (From the Akashic Record) |
| `ga012` | *The Stages of Higher Knowledge* |
| `ga013` | *Occult Science: An Outline* |
| `ga103` | *The Gospel of St. John*, twelve lectures, Hamburg 1908 |
| `ga104` | *The Apocalypse of St. John*, an introductory lecture and twelve, Nuremberg 1908 |
| `ga112` | *The Gospel of St. John and Its Relation to the Other Gospels*, fourteen lectures, Kassel 1909 |
| `ga121` | *The Mission of the Individual Folk Souls*, eleven lectures, Oslo 1910 |
| `ga136` | *The Spiritual Beings in the Heavenly Bodies and in the Kingdoms of Nature*, ten lectures, with the talks editions print beside them: the public lectures on the Kalevala and on occultism and initiation, and two addresses to the Russian members (1912, 1913; on the archive partly under GA 158) |
| `ga137` | *Man in the Light of Occultism, Theosophy and Philosophy*, ten lectures, Oslo 1912 |
| `ga138` | *Initiation, Eternity and the Passing Moment*, seven lectures, Munich 1912, with the special lecture of 30 August on Raphael, Goethe and Herman Grimm, which that edition leaves out (from the archive's SOL translation) |
| `ga139` | *The Gospel of St. Mark*, ten lectures, Basel 1912 |
| `ga144` | *The Mysteries of the East and of Christianity*, four lectures, Berlin 1913 |
| `ga148` | *The Fifth Gospel*, eighteen lectures, 1913 and 1914, from three editions |
| `ga157` | *The Destinies of Individuals and of Nations*, fourteen lectures, 1914 and 1915 |
| `ga234` | *Anthroposophy, an Introduction*, nine lectures, Dornach 1924 |
| `ga312` | *Spiritual Science and Medicine*, twenty lectures, 1920 |
| `ga316` | *Course for Young Doctors*, lectures of 1924 |
| `topics` | Topics gathered from several volumes, one quiz each: Scythianus |

- **Source:** the English editions on the Rudolf Steiner Archive that each `book.json`
  names, whose terms the quizzes use. The translations are not ours to copy: pages are
  read into memory and never saved, and questions and answers are in our own words.
- **`book.json`:** the workbook's name, the edition's address, and the tabs: each a
  page (or several, numbered through), and `from`/`to` when it covers only some of its
  paragraphs. A tab's name is its quiz's name in the app, at most 31 characters.
- **`NN.tsv`:** a tab's cards: question, answer, and the paragraph(s) the answer comes
  from ("12" or "12, 14"), as `quiz.py read` numbers them. The paragraphs are for
  checking and stay out of the workbook. Lines starting with # are comments.
- **Names decide the group:** a workbook called "GA 013 Occult Science.xlsx" puts its
  quizzes in the group GA, GA 013 Occult Science (`sampleGroup` in `shared/quiz`).
- **`quiz.py`:** `tabs`, `outline`, `read`, `check`, `review`, `build`, `find`; run it
  without arguments for what they do.
- **Checked twice:** every volume was read against the text by someone other than its
  writer, with `quiz.py review`, which prints each paragraph with its cards and the
  paragraphs that have none. Do the same for a new one: in GA 4 to 13 alone that reading
  found some twenty wrong cards and about 190 whose answer also fitted another question.
  Misprints in an edition are not taught (GA 11: "Osterwald" is Wilhelm Ostwald).
- **After a change:** `quiz.py check`, `quiz.py build`, then regenerate the catalog (the
  command is in `SampleCatalogTest`'s comment). A card whose question or answer changes
  starts again without its progress.

## Topics

`topics/` builds "Steiner topics.xlsx", in the group GA, Topics: one quiz for each topic
Steiner speaks of in several volumes. A topic's tab names the passages it draws on, each
a part of a page, `GA113/English/SOL/19090831p01.html#12-18` being paragraphs 12 to 18
of that page as `outline` numbers a whole page (`#12` is one paragraph; the base is the
archive's `Lectures/` folder). Their paragraphs are numbered through, and `read` and
`review` head each part with its page's title.

- **Finding the passages:** AnthroWiki's article on a topic lists where Steiner speaks of
  it; `quiz.py find <pattern> GA113 GA093 ...` then gives the pages of those volumes, and
  their paragraphs, that match. Translations spell names differently (Scythianus,
  Skythianos), so the pattern allows for both (`s[ck]ythian`). Take a passage with
  enough around it to make sense, not the whole lecture.
- **Cards** ask about the topic and what the passages say of it, by the rules below;
  a question names the volume where the sources differ or the place matters ("In GA 93,
  ..."). Pick needs some twenty cards or more in a tab: a topic with less to say
  becomes part of a wider one.

## Writing cards

The quizzes are played mostly in **Pick**: the question, and four answers to choose
from, the wrong ones being other cards' answers from the same tab. Match pairs up
questions and answers of a tab, and both can be played from answer to question.

1. **Cover the important points.** Every claim the chapter rests on: definitions and
   distinctions, stages and sequences, causes and effects, what corresponds to what,
   the comparisons that carry an argument, objections and how they are met, beings and
   people by name and what they do. As many cards as the text needs, about one for every
   110 to 160 words of a dense chapter, fewer where it repeats itself. Skip asides,
   publishing history and points too vague to ask about fairly. No filler.
2. **In our own words.** Use the edition's terms ("sentient soul"), never its sentences:
   no more than about five words in a row from the text. Paraphrase quotations too.
3. **Ask what the text says.** Read each claim in context: Steiner often states a view
   he then rejects. Name whose view it is when it is not his ("For the naive realist,
   what ...?"). Questions ask what the book says; they do not judge it. Nothing is left
   out for being sensitive, dated or offensive (race and peoples, sex, suicide): eb wants
   to know what is in there. Such claims get cards like any other, in the book's own
   terms, named as the book's ("in Steiner's account").
4. **A question stands alone.** It names its subject (not "this", "here", "the second
   one") and has one clear answer; up to about 120 characters, at most 160.
5. **Short answers:** a term or a phrase, up to about 8 words, at most 90 characters.
   Lower case unless a name, no full stop. Never a word the question gives away, and no
   yes/no answers.
6. **No answer may also be right for another question of the tab**, under another name
   or as a part or a wider version of it, since Pick would offer both. ("the Thrones" and
   "Spirits of Will": one card, answer "the Thrones, or Spirits of Will".) Each answer is
   used once per tab. Ask a fact from one side only.
7. **Answers of the same kind come in groups** (members of man, beings, stages, feelings,
   causes), worded alike, so the form of an answer does not give it away. A tab with
   one name among thirty clauses is too easy: ask for several names, or rephrase.
8. **Lists** are better as several cards (which comes first, what each one does) than as
   one long answer.

## Checking cards

Every volume is read by someone other than its writer, against the text and correcting
the `.tsv` files in place. `quiz.py review <book> <tab> [from]` prints each paragraph with
the cards that cite it, and "(no card)" where none does. For each card:

1. Is it true to its paragraph? Right subject, direction, order and number, and the right
   holder of the view: not just words that occur there. A misprint is never taught.
2. Can a player answer it from knowing the text? Clear, standing alone, one answer, not
   given away by the question, not a trivial aside.
3. Could any *other* answer of the tab also be called right: another name for the thing, a
   part of it, a wider or narrower version, a synonym? Print the tab's answers as a list
   and go through every question against it. This is by far the most common fault.
4. Is it in our own words?

Then coverage: an important point without a card gets one (rule 3: sensitive ones too),
and the weakest, trivial or repetitive cards go, above all where a tab has more than about
55. Rerun `quiz.py check`. Report the cards before and after, what was wrong in each
factually wrong card, and how many were ambiguous, dropped and added.
