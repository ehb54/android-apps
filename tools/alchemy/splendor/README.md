# Quizzes on Splendor Solis

Questions, in our own words, on *Splendor Solis*, the alchemical treatises that go under the name of
Solomon Trismosin, and a picture quiz of the manuscript's 22 paintings. Built with
`tools/steiner/quiz.py`, whose README has the rules for writing and checking cards.

## The text

*Splendor Solis: Alchemical Treatises of Solomon Trismosin, Adept and Teacher of Paracelsus*, "with
explanatory notes by J. K.", London: Kegan Paul, Trench, Trubner & Co., no year on the title page; archive.org and
the libraries date it 1920. It is in the public domain in the United States (published before 1931).

- The cards are written from archive.org's reading of Cornell's copy (`cu31924012366021`), the cleaner of
  two scans. The other (`splendorsolisalc00tris`) was compared with it word by word; `book.json` lists what
  was mended. The pictures come from the second scan.
- The manuscript J. K. describes is dated 1582 (British Museum). The treatises were first printed in the
  *Aureum Vellus*, Rorschach 1598, the year in the workbook's name.
- `cache/` holds the text and the scan and is git-ignored. The book's text is not in the repository or the workbook.

## The quizzes

`Alchemy 1598 Splendor Solis.xlsx`, 353 cards in eight tabs, which keep three voices apart. A question says whose a claim is.

| Tabs | Cards | Whose |
|---|---|---|
| 01 to 05 | 31, 46, 32, 41, 41 | Trismosin's preface and seven treatises, with the philosophers he quotes |
| 06 | 54 | his wanderings in search of the Stone, Avicenna's seven rules, the Red Lion process as Schmieder summed it up |
| 07 | 60 | J. K.'s descriptions of the 22 pictures |
| 08 | 48 | J. K.'s introduction, his remarks on the process, his notes |

`SPS pictures 1 The 22 paintings.zip`, 22 cards: a card shows a painting, cut out of its flowered margin or, for the
seven flasks, to the flask and the chariot above it; the answer says what it shows, and after it stands what the
treatise or J. K. says. The link between a painting and a chapter is the caption printed under the plate.

- The plates are black and white. Colors are J. K.'s, from the manuscript, and are asked as his.
- The amounts in the Red Lion process are left out: it works with corrosive sublimate and fulminating gold,
  and J. K. himself warns of it. Cures are asked as what the book claimed.
- Left out: lists of titles, shelf marks and editions in J. K.'s notes, and what the Seventh Treatise says of marcasite (it is not
  clear there what is being compared).
- Every card was read by a second reader against its text, the pictures beside their plates; the cards that reading added or
  changed were read once more by another.

## Where the book differs from the usual account

The cards ask what the book says, as the account of the one who says it, and carry no correction. The usual
account is given here from general knowledge; it was not looked up.

- The heading over Trismosin's wanderings gives 1498 for the *Aureum Vellus* (06); J. K. gives 1598 with the Red Lion
  process. Both stand, each in its place.
- Aeneas goes to the tree with golden branches with Silvius (02); in Virgil it is the Sibyl who leads him. Galen
  tells of the herb Lunatica (02); J. K. notes that no alchemical works are ascribed to him.
- J. K. sees Mercury in the chariot above the twelfth picture (07, pictures), with a reaping hook and dragons, which
  usually belong to Saturn. On the wheels he reads Capricorn and Cancer for Mars, Aries and Libra for Venus, Scorpio
  for the Moon (07); the usual houses are Aries and Scorpio, Taurus and Libra, and Cancer.
- J. K. sees a queen or a young king in the seventh picture (07); the third parable has the King of the Earth.
- The queen's scroll in the fourth picture reads "Lac Virginum" on the plate; J. K. has "Lac Virginis". The picture's card names both.
- J. K. lets Geber flourish at Seville about 800 (08); the usual account has Jabir at Kufa. The sea serpent, he
  supposes, may have survived the Deluge (08).

## Commands

    python3 -I tools/alchemy/splendor.py tabs | outline NN | read NN | review NN | check | build
    python3 -I tools/alchemy/splendor_pictures.py fetch | extract | check | sheets | build

`build` writes the workbook or the zip to `apps/quiz/samples/`; then the catalog is regenerated
(`apps/quiz/DESIGN.md`). The pictures need Pillow (`tools/pictures` has it) and, for `extract`, Ghostscript.
