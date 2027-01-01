# Quizzes on old alchemical texts

Questions and answers, in English and in our own words, on alchemical texts in editions that are in the public
domain in the United States. Each text has a folder with its cards and a README on its edition, its rights and its
cards, and a script beside the folders that reads it. In the app they are in the group Alchemy, a group for each
workbook, by the year in its name.

| Folder | Text | Edition read | Quizzes | Cards |
|---|---|---|---|---|
| `pearl` | Bonus of Ferrara, *The New Pearl of Great Price* (1546) | A. E. Waite, London 1894 | 21 | 772 |
| `turba` | *Turba Philosophorum* (1572) | A. E. Waite, London 1896 | 8 | 368 |
| `splendor` | Solomon Trismosin, *Splendor Solis* (1598) | "J. K.", London 1920 | 8 | 353 |
| `antimony` | Basil Valentine, *The Triumphal Chariot of Antimony* (1604) | A. E. Waite, London 1893 | 11 | 407 |
| `flamel` | Nicolas Flamel, *Hieroglyphical Figures* (1612) | Orandus's English of 1624, reprint of 1890 | 6 | 273 |
| `atalanta` | Michael Maier, *Atalanta Fugiens* (1617) | the Latin, Oppenheim 1618 | 11 | 491 |
| `geber` | *The Works of Geber* (1678) | Richard Russell's English, reprint of 1928 | 19 | 602 |
| `museum` | *The Hermetic Museum*, 22 tracts (1678) | A. E. Waite, London 1893 | 53 | 2,180 |
| `atalanta/pictures` | the title page and the 50 emblems of *Atalanta Fugiens* | | 2 | 55 |
| `splendor/pictures` | the 22 paintings of *Splendor Solis* | | 1 | 22 |

```
python3 -I tools/alchemy/<folder>.py read <folder> [tab [paragraphs]]
python3 -I tools/alchemy/<folder>.py check <folder> [tab]
python3 -I tools/alchemy/<folder>.py build <folder>
```

The commands are those of `tools/steiner/quiz.py`; each README says where its script differs. The texts are fetched
from archive.org into a `cache/` beside the cards, which git ignores. `atalanta_pictures.py` and
`splendor_pictures.py` cut the pictures out of their scans and build the picture quizzes.

## Rules for these cards

The rules of `tools/steiner/README.md` ("Writing cards", "Checking cards"), and:

- **The book's own account.** The question says whose claim it is where that matters. Nothing is left out, softened
  or put right because it does not match history, chemistry, another source or another page of the book; where a book
  has two versions, both can be asked. Each README lists such places. Only what cannot be read, and what the scan
  misread, has no card.
- **No recipes to follow.** These texts work with poisons such as antimony and mercury. Cards ask what an author
  claims, sees or calls a thing; none gives a dose or a procedure to carry out.
- **Every card is read by someone other than its writer**, beside the text, and cards added or changed then by
  another reader.
