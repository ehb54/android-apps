# Quizzes on *The New Pearl of Great Price*

Questions and answers on the *Pretiosa Margarita Novella* of Bonus of Ferrara, a treatise for and against
alchemy written at Pola in Istria in 1338, by its own closing words, with what Janus Lacinius put around it
when he had it printed in Venice in 1546. Built into an online Quiz sample, `Alchemy 1546 New Pearl of Great
Price.xlsx`: 21 quizzes, 772 cards. `../pearl.py` reads the text; its commands are those of
`tools/steiner/quiz.py` (see its docstring):

```
python3 -I tools/alchemy/pearl.py tabs       # the quizzes, their words and cards
python3 -I tools/alchemy/pearl.py read 05    # a tab's text, its paragraphs numbered
python3 -I tools/alchemy/pearl.py check      # look every card over
python3 -I tools/alchemy/pearl.py build      # write the workbook to apps/quiz/samples/
```

## The text

- **Edition:** *The New Pearl of Great Price. A Treatise concerning the Treasure and most precious
  Stone of the Philosophers*, "the original Aldine edition translated into English", London: James Elliott
  and Co., 1894, edited by Arthur Edward Waite. Printed before 1931, so in the public domain in the
  United States. The cards are in our own words all the same, and the workbook does not carry the text.
- **Date in the file name:** 1546 is the year Waite's preface gives for the first print (Aldus, Venice). Lacinius's
  is an abridgment of Bonus, and Waite's an abridgment of Lacinius: a card says what this English edition says.
- **Source:** archive.org's reading of a scan (`newpearlofgreatp00laciiala`), mended word by word from the readings
  of two other copies of the same edition (`gri_33125012915100`, and `india.history.resource.111132`, which stops
  after the Epistle of Bonus). `pearl.py mended` lists every change and every word left doubtful; `misread` in
  `book.json` mends what all three garble. A few fractions in the recipes cannot be read; the text then has
  "[fraction unread]", and no card asks for them.
- **Left out:** Waite's preface, his one footnote, and the index at the end. The pictures (seven signs of the metals,
  six trees, the king in his palace) are not in the text; their descriptions are, and have cards.
- **Paragraphs** are numbered from 1 in each tab. The book has some of 800 words; `pearl.py` cuts them at
  sentences into pieces of about 200. If it changes how it divides the text, check every card's number.

## Files

- `book.json`: the workbook, the scans, `misread`, the first words of each section of the book, and the tabs.
- `NN.tsv`: a tab's cards: question, answer, and the paragraphs that hold the answer.
- `cache/` (git-ignored): the three texts, fetched once, and the mended one.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **Whose claim it is.** Bonus sets out the case against the Art, then the proofs, then the answers, quoting
  authorities all through. A question says whether it asks for an objection, Bonus's answer, or an
  authority he quotes. Lacinius speaks in his dialogue and figures; the extracts at the end are named for
  Arnold, Raymond, Rhasis, Albertus, Thomas or Michael Scotus, as Lacinius gives them.
- **Not as chemistry or medicine.** Recipes and virtues are asked as the author's, for what is done and what it
  means, never as steps to follow.
- **One thing, many names.** The book itself says that ferment, coagulum, poison, theriac and body are one. A
  question names the sage, the image or the stage, so that one answer of its quiz fits.
- **Nothing is left out** for being sensitive, dated or offensive.

## Where the book differs from the usual account

The cards ask the book's own account, each as that of the one who gives it. Where that differs from the usual one
(from general knowledge, not looked up):

- **Authors and sayings:** Plato first wrote the Gospel and S. John completed it, for which Bonus cites the eighth
  book of S. Augustine's Confessions (usually the seventh, on the Platonists' books); Pythagoras called man the
  measure of all things (usually Protagoras); Aristotle wrote the Epistle to Alexander, which Bonus defends
  against those who call it a forgery (tab 06 asks both sides).
- **History:** the Art was first known to Adam, or revealed to Enoch, who is Hermes; Plato, Homer, Virgil and Ovid
  were adepts; Raymond Lully wrote 500 volumes in the Art's defence.
- **Nature:** frogs and a calf come into being in the clouds, bees, locusts and scorpions out of carcases; 150 tons
  of iron fell from the sky near Vergen; the bread of Corascenus turned to stone in Arabia.
- **Two versions in the book:** in iron and copper the quicksilver was burnt (tab 15, Chapter VII), or only the
  sulphur (Chapter VIII). Both are asked, each by its chapter.
- **Words** stand as the edition prints them: Vergen, Corascenus, scatesis, chibric, cinaprium, Barsenus, Jamen
  alum, salt alchali.

Without a card: the misreadings of the scans; Bonus's answers to some objections (12, 13, 15, 17 to 19, and
Aristotle's fourth) that only point elsewhere; the weights and strings of steps in the recipes.

## How the cards were checked

A second reader, who had not written them, compared every card with its paragraphs and mended or added some; a
third read the cards the second had added or changed. The points of the book first passed over as slips were put back
as its own account, and read by a fresh reader.

| Quiz | Cards |
|---|---|
| NPP 01 Lacinius and Bonus | 36 |
| NPP 02 The king in his palace | 36 |
| NPP 03 The case against the Art | 48 |
| NPP 04 Proofs of the Art | 44 |
| NPP 05 Why the Art is hard | 37 |
| NPP 06 One Art, a gift of God | 40 |
| NPP 07 The Art of many names | 33 |
| NPP 08 The objections refuted | 33 |
| NPP 09 Answers to Aristotle | 29 |
| NPP 10 How metals are generated | 45 |
| NPP 11 Proved another way | 28 |
| NPP 12 Quicksilver and sulphur | 35 |
| NPP 13 Elements and ferment | 50 |
| NPP 14 Theriac, poison and milk | 33 |
| NPP 15 The embryo, and a letter | 40 |
| NPP 16 Arnold's Rosary, 1 | 39 |
| NPP 17 Arnold's Rosary, 2 | 34 |
| NPP 18 Raymond Lully's letter | 29 |
| NPP 19 Rhasis's Light of Lights | 37 |
| NPP 20 Albertus and Thomas | 40 |
| NPP 21 Michael Scotus on gold | 26 |
| **All** | **772** |
