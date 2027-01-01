# Quizzes on what Rudolf Steiner says of Parzival and the Grail

Topic quizzes, in English, like those of `tools/steiner/topics`: each gathers what Steiner says
of one subject in several volumes of the complete edition (GA). They are built into one online
Quiz sample, `Grail 1913 Steiner on the Grail.xlsx`, beside the workbooks on the medieval Grail texts.

| Tab | Quiz | Volumes | Cards |
|---|---|---|---|
| 01 | STG 01 Parzival's question | GA 149, 148, 210, 54, 92, 218, 238 | 45 |
| 02 | STG 02 The Grail's guardians | GA 113, 54, 204, 109, 112, 214, 90a, 92, 210 | 45 |
| 03 | STG 03 The Grail in the stars | GA 149, 240, 201 | 45 |
| 04 | STG 04 Klingsor and Amfortas | GA 145, 144, 92, 97, 238 | 45 |

The year in the file's name is that of the lectures at the center of the set, *Christ and the
Spiritual World: The Search for the Holy Grail* (GA 149, Leipzig, 28 December 1913 to 2 January 1914).
The lectures used here run from 1904 to 1924.

## Source and rights

The English translations on the Rudolf Steiner Archive, in the editions `book.json` names. They
are copyrighted: pages are read into memory and never saved, the cards are in our own words, and
the workbook does not carry the text.

## Files

- `../steiner.py` is a thin script on `tools/steiner/quiz.py`; its commands are `tabs`, `outline`, `read`,
  `check`, `review` and `build` (see its docstring). `check` also reports a question that a volume's own quiz
  in `tools/steiner` asks word for word.
- `book.json` names the workbook and the tabs. A tab's `page` lists its passages, each a part of a
  page (`page.html#12-18`), as in `tools/steiner/topics`; their paragraphs are numbered through from 1.
- `NN.tsv` holds a tab's cards: question, answer, and the paragraphs that hold the answer.

## Writing and checking cards

By the rules of `tools/steiner/README.md` ("Topics", "Writing cards", "Checking cards"), and:

- **The volume is named in every question** ("In GA 149, ..."). Steiner told the story many times over twenty
  years, to different ends, and the accounts differ: the advice not to ask is a lesson in inner calm in
  GA 92 and the voice of an older age in GA 210; the guardians of the Grail are knights, Templars,
  initiates or chosen dead. Each is asked as its own volume's.
- **Whose claim.** What Steiner says is asked as his, also where history, Wolfram or another source has
  it otherwise. Where he retells Chrestien de Troyes, the question says so.
- **Names.** The editions write Parzival, Parsifal, Perceval and Percival; the cards always write Parzival, and
  Amfortas and Klingsor for the other two.
- **Not the volumes' quizzes again.** The same passages have cards in the quizzes of `tools/steiner`. These ask other
  points, or ask the same one from another side.
- **Read by others.** A second reader, who had not seen the writing, compared every card with its
  paragraphs and found two wrong answers; the 48 cards changed after that went to a third, who found none wrong.

## Left out

- The densest passages were taken, not every mention: 109 quizzes in `tools/steiner` have a card that names
  Parzival, the Grail or one of its people. Among those left out are the occult seals (GA 99, 101, 104a,
  284), the Lodge of the Grail and Freemasonry (GA 93) and Wagner's life and the making of his *Parsifal*
  (GA 55, 65, 68b, most of GA 92 and 97).
- Lohengrin has cards only where he stands for the Grail's work in the world.
