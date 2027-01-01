# Quizzes on Parzival and the Grail

Questions and answers on five books about the Grail and on what Rudolf Steiner says of it, built
into online Quiz samples in the group Grail. Each folder's README gives its text, its tabs, how its
cards were checked, and where the books disagree; each script's docstring lists its commands, which
are those of `tools/steiner/quiz.py`.

| Folder | Text | Quizzes | Cards |
|---|---|---:|---:|
| `parzival` | Wolfram von Eschenbach's *Parzival*, Jessie L. Weston's translation of 1894 | 34 | 1,935 |
| `highhistory` | *The High History of the Holy Graal*, Sebastian Evans's translation of 1898 | 34 | 1,754 |
| `malory` | Malory's quest of the Sangreal, *Le Morte d'Arthur*, Books XIII to XVII | 12 | 580 |
| `peredur` | *Peredur the Son of Evrawc*, Lady Charlotte Guest's translation | 4 | 179 |
| `ritual` | Jessie L. Weston, *From Ritual to Romance*, 1920 | 15 | 674 |
| `steiner` | topic quizzes on Parzival and the Grail from several volumes of Steiner's lectures | 4 | 180 |

- **The year in a workbook's name** keeps the books in order. For the medieval ones it is rough.
- **Texts.** The five books are Project Gutenberg's, public domain in the United States, and are
  fetched into each folder's `cache/` (git-ignored). Steiner's lectures are read from the web and never
  saved, as in `tools/steiner`, and their cards are in our own words.
- **The books' own accounts.** The Grail is a stone in one book, a dish in another and takes five forms in a
  third, and the books disagree about who finds it. Each card asks what its own book says, names the
  teller where two accounts differ, and corrects nothing.
- `peredur.py` and `ritual.py` use what they share from `malory.py`, so the three stay together.
