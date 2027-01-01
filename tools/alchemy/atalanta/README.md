# Quizzes on Michael Maier's *Atalanta Fugiens*

Questions and answers, in English and in our own words, on Michael Maier's alchemical emblem book
*Atalanta Fugiens, hoc est, Emblemata nova de secretis naturae chymica*: fifty emblems, each with a
motto, an engraving, an epigram, a fugue for three voices and a discourse of two pages. Built into

- **`Alchemy 1617 Atalanta Fugiens.xlsx`**: 491 cards on the text, in 11 tabs, one quiz each;
- **`ATF pictures 1 Title page, emblems 1 to 25.zip`** (30 cards) and **`ATF pictures 2 Emblems 26 to
  50.zip`** (25 cards): the engraving is the question, its motto the answer.

| Tab | Pages | Cards |
|---|---|---|
| ATF 00 Title page to preface | 1–10 | 29 |
| ATF 01 to ATF 10, five emblems each (1 to 5, ... 46 to 50) | 12–211 | 45, 45, 46, 46, 46, 45, 48, 47, 47, 47 |

## Source and edition

- **Edition:** the Latin one, with German verses beside the mottoes and epigrams, that Hieronymus Galler
  printed in Oppenheim for Johann Theodor de Bry. Our copy's title page says 1618; the dedication is dated
  Frankfurt, August 1617, and the first printing came out that year, hence the 1617 in the workbook's name.
- **Copy:** archive.org's `atalantafugiensh00maie` (the Getty Research Institute's), its PDF and its plain
  text and nothing else; `atalanta.py fetch` gets both once into `cache/` (git-ignored). Their checksums were
  compared with the ones archive.org lists.
- **Read from the pictures of the pages.** The scan is excellent and the print large, so the Latin was read
  from page images rendered from the PDF. The machine's plain text (long s as f, words run together) only
  helps to find a name (`find`); no card comes from it.
- **Pages** are the book's own numbers (the PDF's page is 8 more), counted on where the printer slipped: 79 is
  numbered 78, 87 is 67, 118 is 18, 136 is 126, 143 is 133, 146 is 149, 162 is 163, 171 is 155, 200 is 184 and 207 is
  107. Emblem N has page 8 + 4N (fugue, German motto and epigram), 9 + 4N (emblem, Latin motto and epigram), 10 + 4N and
  11 + 4N (discourse). Some headings are misprinted too: fugue 8 says IV, fugue 26 XXII, German epigram 15 XI, emblem
  44 LXIV, emblems 25 and 31 "Discursus"; the German motto of 20 repeats the end of 19's. Cards number an emblem by its
  place.
- **Motto 40** has "aqua sanctitatis" (holiness) in Latin and "Wasser der Gesundheit" (health) in German; the
  picture card and a card of tab 08 give both.
- **Rights:** text and engravings are in the public domain. The cards are in our own words, translated from the
  Latin here; no modern translation was used, and the book's text is not in the workbook.

## What is in and what is left out

- **In:** the title page, the author's epigram, the dedication and the preface (tab 00), and every emblem: what its
  motto and epigram say, the myths, beasts, places and authorities the discourse names, what they mean for the
  Work, its comparisons and reasons. About eight cards an emblem.
- **Whose claim it is.** Alchemy, natural history and medicine of 1617 are asked as Maier's or as the author's he
  names, never as fact. Nothing is left out for being dated or offensive; it is asked as the book's.
- **Left out:** the fugues' music and its index (page 212), the note on the music and the errata (213 and 214); the German
  verses where they only repeat the Latin; passages whose reading or syntax was not certain; recipes as recipes.
- **Also left out**, to keep a tab at about 45: asides such as Plato's untaught boy (21), the dragon's cub revived by a herb (25),
  Avicenna's "virgin's milk" (18), the quartan fever (13), the Colossus (23) and Merlin's dragons (50).

## Where the book differs from the usual account

The cards ask Maier's own account, as his or as that of the author he names, and carry no correction. For whoever compares
them with other books, these points are told otherwise elsewhere (from general knowledge, not looked up):

- Timotheus of Miletus plays for Alexander (preface); "a physician and a farmer" is Plato's saying (Discourse 6); Pegasus's
  spring is on Parnassus (10, 38); Hesiod has Saturn's stone set up on Helicon (12); Scaevola is a Lucius (20); Jupiter castrates
  Saturn (22); the Sabaeans throw their kings on the dung heap (24); Tacitus tells of the dragon caught in Africa (25); the
  comparison with bird and horse is Cicero's (26); Ptolemy, who had Pompey killed, is Egypt's last king (31); Pliny's Ariston
  was once Aristusa (33); the verses on the phoenix are Virgil's (43); Delphi is in Boeotia (46); Pythius asks for his youngest
  son (48).
- **Two versions in the book:** Tantalus wins Hippodamia in the chariot race (44), and Pelops marries her (46). A card for each.
- **Without a card:** the physician of a French King Louis "II." (page 202), which may be the printer's for XI.

## Files and commands

- **`book.json`**: the workbook's name, language (`la`) and tabs with their pages.
- **`NN.tsv`**: a tab's cards, as in `tools/steiner`: question, answer, and the page(s) the answer stands on. The
  pages are for checking only and stay out of the workbook.
- **`../atalanta.py`**: `fetch` (download, then render the pages with Ghostscript), `tabs`, `pages <tab>`,
  `review <tab> [emblem]` (each page with its cards), `find <pattern>`, `check [tab]`, `build`.
- **`../atalanta_pictures.py`**: `extract` (the engravings at the scan's 500 dpi, into `cache/`), `check`, `sheets`
  (every card with its picture, to look at), `build`. It needs Pillow (`tools/pictures`' environment has it).

After a change: `python3 -I tools/alchemy/atalanta.py check` and `build`, the same for `atalanta_pictures.py`, then
regenerate the catalog (the command is in `SampleCatalogTest`'s comment). A card whose question or answer changes
starts again without its progress.

## The pictures

- **`pictures/<N name>.tsv`**, a card a line: the picture (`05` is an emblem, `t1` a scene of the title page), the part
  to keep, boxes to blank, the answer (at most 48 characters), a fact shown after it (86) and a hint (72).
- **`pictures/corners.json`** holds the four corners of each engraving's frame, found by a script and looked at; the
  engraving is straightened to them, so the motto above and the epigram below are cut off. The title page's names of
  its figures are cropped or blanked. The words in the scrolls of emblems 26 and 43 are part of the engraving, not the
  motto, and stay.
- Unclothed figures are shown as they are.
- The quizzes are about 7 MB each: the engravings are dense line work, and a lower WebP quality saves little before it blurs.
- The mottoes are shortened to fit; the engraver is not named on the title page (usually held to be Matthaeus Merian).

## How the cards were checked

Every card was read twice, as in `tools/steiner`, the second time by someone other than its writer who compared it with
the page (the text) or looked at the engraving, the motto and the epigram (the pictures). The cards that this second reading
added or changed were then read by a third.

- **Text:** 445 cards were written. The second reading found one that misread the Latin (Discourse 31: kings are revered
  through the stone, not the stone in kings' diadems). Four were ambiguous, one was reworded to say whose saying it is, 13
  were dropped as asides or repeats, and 46 added.
- **Pictures:** 55 cards. Three were wrong (4, 18 and 25: a claim too strong, a word not in the Latin, the brother and sister dying
  too), one fact was not in the book (Hercules on the title page), one hint pointed to another emblem (28).
- **Third reading:** the 64 cards (55 of the text, 9 of the pictures) that had been added or changed: none was wrong, two
  were reworded because they could be misunderstood.
- **Put back afterwards:** 13 cards on points of Maier's that had been left out because other sources tell them otherwise, and
  two questions reworded for that reason (Plato's city, Pythius's youngest son). A fresh
  reader compared the 15 with the pages: none was wrong, one was reworded.
- **`check`** still prints a few "look:" hints about a short answer inside a longer one ("fire", "air", "water",
  "Mercury", "Pelops"); they were looked at and are harmless.

