# Quiz: design note

Quiz is a flash-card app ported from a terminal quiz program first written in
1980 (C, on a Kaypro) and last revised in 1993 (C++). The original's source is
not in this repository; this note records its rules, which the app keeps, and
what changed for a phone.

## The idea

Minimal UI, and recall that is checked rather than assumed: you type the
answer, one miss wipes out a card's progress, and a session cannot be left
until every missed card has been answered right on the first try.

## Rules kept from the original

**Cards and directions.** A card has side A and side B. A quiz runs A → B
(shown A, type B) or B → A, and each direction keeps its own statistics.

**Statistics per card and direction** (`model/Model.kt`, `Stats`):
- `asked`: times asked.
- `rightFirst`: consecutive right-first-try answers. Any miss resets it to 0.
- `wrong`: misses, capped at 3 and never decaying.
- **level** = `rightFirst - wrong`. Past misses raise the bar: a card missed
  three times needs three more straight rights than one never missed.

**Threshold.** A session asks only cards whose level is below the threshold
(default 1). Threshold 0 asks every card.

**A session** (`engine/Session.kt`):
1. The due cards in the chosen range are asked, shuffled unless shuffle is off.
2. A card stays on screen until answered right. Each wrong attempt is a miss.
3. When it is finally answered, the card's stats are updated: right on the
   first try raises `rightFirst`; anything else resets it and adds a miss.
4. Cards missed in a round are asked again in the next round, until a round
   has no misses. Then the session ends.

Because a card answered right on the first try leaves the session, its level
rises by at most one per session: reaching level 3 takes three separate
sessions, which spaces out the practice.

**Show answer** (typing `!` in the original) shows the answer, counts as a
miss, and hides it again before you type it.

**Timer.** With a timer set, an answer slower than the limit is a miss even
when right. Response times (shortest, average, longest) are reported at the end.
On the phone, a timed session can be paused (see Speed mode, Pausing).

**Confusion penalty.** At the end of a session, any card whose answer you typed
for a different card also gets a miss, since you confused the two.

**Range.** A session can be limited to cards *from*–*to*, by position in the list.

**Files.** `.qzx` is the original export format: plain text, one line for
side A and one for side B, card after card. A trailing side A without a side B
is dropped, as the original import did.

## What changed for the phone

- **Answers match forgivingly:** letter case, extra spaces and Unicode
  normalization form are ignored, ä/ö/ü/ß may be typed as ae/oe/ue/ss, curly
  apostrophes count as straight ones, and keyboard autocorrect is off. Other
  accents still matter (cafe is not café). The original required an exact
  match. Everything else still counts: an answer listing several meanings
  ("to become, get") must be typed whole, commas included. This is
  deliberate; do not change it to accept any one meaning.
- **No leaving a session.** There is no quit button, and Back only says how
  many cards are left. The session is saved after every answer and reopens on
  the next launch, even after Android has closed the app.
- **Cards per session.** Since a session cannot be left, starting a long quiz
  by accident must not mean 300 cards. Without a range, a session asks at most
  *cards per session* due cards (default 20, set per quiz in steps from 5 to
  100, then 250 doubling, 500, 1000, 2000 and on, up to the quiz's size, then
  "all"; a size at or above the quiz's reads "all"), taking
  the first ones in list order; learned cards drop out, so successive sessions
  work down the list. An explicit range still asks every due card in it.
- **Testing escape hatch.** In debug builds, long-pressing the round counter
  offers to leave the session (answered cards keep their results; no confusion
  penalty). Release builds never have it; `ESCAPE_HATCH` in `ui/AskingScreen.kt`.
- **A sample library, picked one by one.** The menu's Sample quizzes screen
  lists every sample on the download site (`samples/catalog.json` next to the
  files, under the Quiz page), whether it is added here, and buttons to add,
  update or remove each one. A file with several quizzes (a workbook's tabs) also
  has Add all beside its name, for its quizzes not added yet, and Update all, for
  the added ones that changed; each shows only while there are any. A group (see
  Groups) has them too, and the menu's Add all and Update all do the same for
  everything in the group open. A file that can't be
  downloaded is tried once, and one message says how many quizzes were not added.
  A few small samples are built into the app and still work offline; the rest
  (the long word lists) are downloaded when added,
  checked against the catalog's fingerprint, and kept in the app's cache.
  Offline, the screen shows the catalog as last fetched. Each added sample quiz
  remembers its source (the file, or `file#tab` for a workbook tab) and a
  fingerprint of its contents, so it is never added twice, and when the site
  has a different version it shows "update available": Update replaces the
  cards and keeps the quiz's name, settings and progress on unchanged cards.
  Removing a sample deletes the quiz (after asking); it can be added again.
  A file is read once for all of its quizzes asked for, which come to the list
  together, and one message tells of all that were added while another was on show.
  With issue reports (see Report an issue), this is the app's only network
  use (the INTERNET permission): it fetches public files, and sends only the
  reports the user makes (for Play's Data safety form).
- **Pictures and sounds instead of commands.** A side starting with `!` ran a
  program in the original (for example a molecule viewer). Here a side can be
  a picture or a sound from the phone (see Sounds below). Neither can be
  typed, so typing asks a card only in the direction whose answer is text.
  Pictures are scaled to at most 1600 pixels, turned upright and stored in the
  app.
- **Zip files carry pictures and sounds:** a `.zip` holds one `.qzx` file plus
  the files, and a side written `!name.png` is the picture of that name,
  `!name.mp3` the sound (by the extension). What a side shows after the
  answer follows it (see Sounds: After the answer). A quiz's text to read is
  a `.txt` file of the `.qzx` file's name beside it (see Reading a text).
  Export writes `.qzx` when a quiz has no pictures, sounds, hints or text,
  and `.zip` otherwise (`exportsAsZip`).
- **Excel workbooks** (`.xlsx`, for example a Google Sheet downloaded on the
  phone): each tab becomes its own quiz, named after the tab, with side A from
  the first column and side B from the second. Rows missing either side are
  left out, and a tab with no complete rows gives no quiz (`engine/Spreadsheet.kt`).
  A third column is a text to read with the quiz, a paragraph a cell (see
  Reading a text).
- **One user.** The original kept statistics per user name; the phone has one.
- **Editing.** Cards are added, edited (statistics kept) and deleted on the
  phone; quizzes are created, renamed, reset and deleted, and so are whole
  groups (see Groups).
- **A session's progress.** Added 2026-12-13 (eb: "a progress percentage or bar
  when working thru a quiz"; the session's, chosen over the whole quiz's). Under the
  top bar of Type, Pick, Speed and Match, a bar and its percentage: the session's
  cards cleared, answered right and not asked again (`Session.cleared`,
  `MatchSession.cleared`), out of all of them. A card right after a miss comes back
  next round, so it does not count yet, and the bar never goes back. The percentage
  rounds down, so 100% means done; the round counter still says what is left.
- **Searching a quiz's cards.** Added 2026-12-06 (eb's report from a quiz's
  page: "Nice to have search here e.g. to search both sides if text"). A field
  above the card list shows only the cards with every word typed, in either
  side's text or the hint, in any order, case and accents ignored as in the quiz
  list's search (`Card.matchesQuery` in `engine/Groups.kt`), with how many match.
  Each card keeps its number in the quiz. A picture or a sound counts only by the
  text it has with it.
- **Copying a card's text.** Added 2026-12-12 (eb's reports from the Latin
  prompts of the Fama Fraternitatis quiz: "Copy to clipboard", "Perhaps a copy
  icon?"), to look a text up elsewhere. A text prompt has a copy button beside it
  in Type, Pick and Speed, and so does each side's text after the answer and in
  Look back. It puts that text on the clipboard as plain text, and its icon turns
  into a check for a moment, since Android 9 says nothing itself. A file's own
  text, which waits for the answer, and Match tiles have none. Leaving the app to
  paste the text pauses a timed session, as any leaving does (see Speed mode:
  Pausing).
  `ui/Clipboard.kt`; the desktop has its own, with Java's clipboard.

## Thousands of quizzes

Added 2026-12-24 (eb: "when adding a lot of quizzes, it gets slower and slower
adding the next one", with GA alone to grow to some 360 volumes of about 10 quizzes
of 50 cards). What keeps the app quick at that size, and what to keep in mind:

- **The quizzes are a `Quizzes`** (`engine/Quizzes.kt`): a list by name with indexes
  by id and by sample. The sample library asks for every sample whether it is added,
  each time it is drawn, so walking the list for each one made every redraw cost
  samples times quizzes. Look quizzes up with `quiz(id)` and `from(source)`, never
  with `find`.
- **A sample file is read once** for all the quizzes added from it. Reading it again
  for each of its tabs was most of the work of adding a volume.
- **What a screen works out from all the quizzes or samples is remembered** until they
  change (the groups, what a search finds, the text each name is searched as).
- **All the quizzes are in memory**, cards and all, and are read when the app starts,
  on all the processor's cores. A card never asked shares one empty record
  (`Stats.None`) for all seven.

## Groups

Added 2026-11-29 (eb: "better navigation for selection in the quiz program so
GA is a group and each ga # is a sub group. similarly for other topic groups and
sub-groups", and "'flattened' search, e.g. view of everything with pictures"),
when the samples had grown to some 250 quizzes. Decisions made with eb:

- **Folders.** The quiz list and the sample library show groups that open like
  folders (chosen over a tree that unfolds in place): a group's row says how many
  groups and quizzes it holds, a tap opens it, Back goes to the group around it,
  and the title shows where one is. Quizzes in no group are at the top. A quiz
  opened from a group comes back to it.
- **A group is a path** on the quiz (`Quiz.group`, `["German", "History"]`), with
  no list of groups anywhere (but for the hearted ones, below): one exists as long
  as something is in it, and when the open one empties, the list shows the nearest
  one that is left.
- **Samples bring their group.** The catalog names each file's
  (`SampleFile.group`), from `sampleGroup` in `engine/Groups.kt`: German and the
  word list (or Reading and the level, for the German reading quizzes and the
  level's words, which come first; or Steiner verses, for the words of the
  Seelenkalender and the Grundsteinspruch), GA and the volume (or Topics, for topics
  gathered from several volumes), Bible and the book ("40 Matthew": its place
  among the 66 books keeps them in order), Rosicrucian and the text ("1614 Fama
  Fraternitatis": the year of its first print keeps the three in order), an author
  and the work ("Manly P. Hall", "1928 Secret Teachings"), Alchemy and the text, Grail and
  the text, Chemistry, French; a new kind of sample gets a line there. A quiz that was
  never moved is in its sample's group by the same rule, so samples added
  before there were groups have theirs too. A group in the catalog that the
  app's rule does not know is kept with the quiz when it is added, so new groups
  need no new app.
- **Any quiz can be moved:** *Move to group…* in its menu, to a group from the list
  or any name typed ("German / Own"; empty is the top). An update of the sample
  leaves it there. A new or imported quiz goes in the group open in the list.
- **The flat view.** Above the list are a search field and filters. Either lists
  every quiz that matches, from all groups inside the one open (at the top:
  everything), each with the group it is in. A search finds every word typed, in
  any order, in the quiz's name or its groups. The filters, which add up: Favorites,
  Recently played, Pictures, Sounds, Due now (in the mode the quiz is set to) and
  Started; in the sample library Pictures, Sounds, Not added and Update available.
  Filters in use stay in sight; the cross in the field, or Back, leaves the flat view.
- **Favorites and recently played.** Added 2026-12-13 (eb: "a quiz-by-date view,
  e.g. find the ones i most recently played", and "a 'heart' mechanism - and thus a
  list favorites"). A heart in a quiz's top bar marks it a favorite (`Quiz.favorite`),
  and the list shows a heart beside it. A quiz remembers when a session of it last
  started (`Quiz.lastPlayed`; quizzes played before this came are not known until
  played again). *Favorites* and *Recently played* are filters like the others, so
  they add up with them and with a search; *Recently played* lists the last played
  first, each with when ("Played today", "Played 3 days ago", by calendar day). A
  sample's update keeps both.
- **Favorite groups.** Added 2026-12-27 (eb's report: "important to also like quiz
  collections e.g. ga147"). A group open in the quiz list, at any depth, has the same
  heart in its top bar, and its row a heart beside the arrow. *Favorites* lists the
  hearted groups first, each with the group around it, then the hearted quizzes; the
  quizzes in a hearted group are not listed one by one. A group is listed when the
  search finds its name or the groups around it, and one of its quizzes passes the
  other filters. Opened from there, Back comes back to the favorites
  (`Browse.from`). The paths are kept beside the quizzes (`favorite-groups.json`,
  `QuizStore.loadFavoriteGroups`); a group's heart goes when its last quiz is
  moved or deleted. The sample library has no hearts, for quizzes or groups.
- **The whole title.** Added 2026-12-27 (eb's report: "Should be able to read the full
  title somehow, e.g. touching it"). A top bar has one line for the title, which the
  buttons and the round counter leave short, so a long name ends in "…". A tap on
  the title, on every screen that names a quiz or a group (`ui/Titles.kt`), shows it
  whole, with the group it is in. In a session the clock stops while it is open, and
  *Show the full title* in the ⋮ menu does the same: Speed's buttons leave the title
  no room at all on eb's phone.
- **Deleting a group.** Added 2026-12-06 (eb's report: "Should be able to delete a
  quiz tree node from every level somehow"). A group open in the quiz list, at
  any depth, has *Delete group* in its menu. It asks first, naming the group and
  how many quizzes it holds, then deletes every quiz in it and in the groups
  within it, with the pictures and sounds no other quiz uses; the list then shows
  the nearest group left. Samples among them can be added again.

## Match mode

A way to practise a quiz, chosen with the **Match** chip in the mode row (Type,
Pick, Match); it has no direction (`engine/Match.kt`, `ui/MatchScreen.kt`).
Decisions made with eb:

- **Blocks.** The session's cards are shown a block at a time, *Pairs per block*
  (default 6, 3 to 10) as two columns of tiles: side A on the left, side B on
  the right, each column shuffled. Tap one tile on each side to pair them. When
  a block is cleared, the next one appears: 24 cards at 6 a block is 4 blocks.
- **Same rules as typing.** A card paired without ever being in a wrong pair
  is right the first time. A wrong pair is a miss for **both** of its cards,
  which also covers the original's confusion penalty. Missed cards come back in
  the next round, a block at a time, until a round has no misses; the
  threshold, range and cards-per-session settings work as in typed sessions.
- **Its own level.** Each card keeps a separate match record (`statsMatch`):
  recognizing a pair is easier than typing an answer, so matching never makes a
  card learned for A → B or B → A. The card list shows the level of the
  selected mode, and Reset statistics clears all three.
- **Fillers.** A block short of cards (the end of a round, or a small retry
  round) is topped up with other cards of the quiz that are not still to be
  asked, so a few cards still make a full block to choose from. Fillers are
  not scored, but a wrong pair with one still counts as a miss for the scored
  card.
- **The last pair of a block is no choice**, with one tile left on each side,
  so it is not scored (eb, 2026-11-14: it "isn't really a good user choice, as
  it is default"). It still has to be made, for the practice, and its card, if
  it was never in a wrong pair, comes first in the next block (a missed one
  comes back next round anyway). The exception, so a card cannot come back
  forever: a block that scores nothing but its last pair counts it, as when
  such a card comes back alone at the end of a round, among fillers.
- **Same content, either way.** Two cards showing the same thing (two side Bs
  reading "time") may be paired either way round.
- **Pictures and sounds** are tiles like text, on either side, since nothing
  is typed. A sound tile is its own play button: a tap anywhere on it plays it
  and picks it, and a tap on it once picked plays it again. Changed 2026-11-13
  (eb: pressing play "should select" the tile); it used to have a button that
  only played, so listening never made a pair. Now a sound tapped while a tile
  on the other side is picked makes a pair: listen first, then pick its match.
  A third tap on a picked sound tile lets it go (and stops it), as a second
  tap does any other picked tile (eb, 2026-11-14: "some way to unselect").
- **No tile cuts its text off** (eb, 2026-11-29, with whole questions on the
  tiles: "the text should wrap and/or shrink in the boxes"; they were cropped
  after three lines, which upright was often). A row of tiles grows to its
  longest text while the block fits the screen; past that the block's text
  shrinks, one size for all its tiles, from 14 to 11 sp; what still does not
  fit makes its row taller and the screen scrolls (`ui/FitTiles.kt`). Text also
  shrinks before a word too wide for its tile would be broken. Short text looks
  as it always did. The text a pair just made shows beside its sound or under
  its picture shrinks instead, so the tiles stay put.
- **No leaving**, as in typed sessions: Back only says how many cards are left,
  and the session (block, pairs made, misses) is saved after every pair and
  resumes on the next launch. The debug-only long press on the round counter
  leaves a match session too; an unfinished block is not scored.

## Pick mode

The **Pick** chip: one card at a time, as in typed sessions, but the answer is
picked from a few choices instead of typed (`engine/Session.kt`, which runs
both, and `ui/PickScreen.kt`). Decisions made with eb:

- **Choices.** *Choices* per card (default 4, 2 to 8): the card's own answer and
  other cards' answers from the whole quiz, in random order, never two showing
  the same thing, so exactly one is right. A small quiz offers fewer.
- **Direction** as in typing: A → B shows side A and offers side Bs.
- **Stay until right.** A wrong choice is marked and cannot be picked again;
  the card stays until the right one is picked, counts as missed, and comes back
  next round. The timer, threshold, range and cards-per-session settings work as
  in typed sessions.
- **Confusion penalty.** A wrong choice is another card's answer, so that card
  gets a miss at the end of the session, as when its answer is typed.
- **Its own levels**, one per direction (`statsPickAToB`, `statsPickBToA`):
  picking from a few choices is easier than typing, so it never makes a card
  learned for typing or for Match.
- **Pictures and sounds** can be prompts and choices; a card whose answer is a
  picture or a sound is asked in Pick mode but not in typed mode.
- **Sound choices take two taps** (eb, 2026-11-14: picking a sound meant
  pressing each to hear it): the first tap on one plays it and marks it, a
  second on the marked one picks it. Another tap plays and marks another, so
  each can be heard, as often as wanted, before one is picked. A wrong pick
  clears the mark. Before, each had a small play button and a tap elsewhere
  on it picked it, so a tap meant to listen could pick.
- **Tiles for many pictures** (eb, 2026-11-05): more than four choices that
  are all pictures or sounds sit two to a row, at the same picture size, so
  eight take four rows. Text choices keep the whole width, since long answers
  would wrap at half of it.
- **Long choices** are shown whole, as Match tiles are: their text shrinks from
  16 to 14 sp if that fits it in the usual height, and otherwise the choice grows.

## Speed mode

The **Speed** chip (eb, 2026-11-05: "a pick mode that goes on forever until
quit ... the goal here is speed of recognition"): picking as in Pick mode, a
level at a time, until you stop (`engine/Speed.kt`, `ui/SpeedScreen.kt`).
Decisions made with eb:

- **Levels go up by themselves.** A run takes a fixed set of cards: the range,
  or else the first *cards per session* cards. Level N asks those whose speed
  level is below N, as Pick would with threshold N, with the same rules (a
  wrong choice is ruled out, missed cards come back in rounds, confusion
  penalty at the level's end). When a level is done, level N + 1 follows,
  asking every card again. There is no threshold setting in this mode.
- **Its own level per card**, one per direction (`statsSpeedAToB`,
  `statsSpeedBToA`), since its levels rise many times in one sitting, plus
  each card's latest time to a right first pick (`speedMillisAToB/BToA`). The
  card list shows both ("level 3 · 1.2 s"), and the quiz page names the three
  slowest cards. Pick's own levels are untouched.
- **A run continues where the last one got to** (eb, 2026-11-05: "one always
  wants to get to higher levels"). The quiz keeps the level being played, per
  direction (`Quiz.speedAToB/BToA`, a `SpeedPlace`), from a level's first
  right pick and at each level's end, so there is no Save: *Stop* keeps it.
  The quiz page then offers *Continue level N*, which plays level N from its
  start, asking every card below N: a missed card drops below level 0, and
  without this a new run would start at level 1 with only the missed cards,
  one *Go on* per level until they caught up. Without a place yet (or when no
  card is below it), a run starts one level above the lowest card. The place
  also keeps that level's previous average and median, for the comparison
  and the tightened time limit. *Reset statistics* forgets it.
- **Between levels, a results screen**, so reading it is not timed: right first
  time, misses, average and median time (with the level before's), fastest and
  slowest, the three slowest cards, and cards marked missed by confusion. Times
  are of right first picks in the level's first round. Then *Go on to level N*
  or *Stop*.
- **An exit**, unlike the other modes: *Stop* in the top bar shows the level
  so far, and *Done* ends the run. Back asks first. Picks are saved as they
  happen; a level left unfinished gets no confusion penalty.
- **Speed is measured; pressure is optional.** The *Timer* setting limits
  every level (too slow is a miss). *Tighten the time limit* makes each level's
  limit 1.5 times the level before's median, rounded up to a tenth of a second,
  never above the timer.
- No due counts: the quiz list line leaves Speed out, and its chips show no
  numbers.
- **Pausing** (eb, 2026-11-05: "does the timing stop if another app (e.g. a
  call) gets focus? is there some way to pause?"). The clock is a `Stopwatch`
  (`engine/Stopwatch.kt`) that counts only while running. In any timed session
  (Speed, or Pick and Type with the timer on) the top bar has a pause button,
  and the app pauses by itself when it leaves the screen (`ui/Away.kt`: a call
  answered, Home, the app switcher, the screen turning off; on the desktop,
  the window losing focus). While paused, the card is hidden behind *Resume*
  (`ui/Paused.kt`), so a pause is no time to study it; time before the pause
  still counts, time paused does not, and a sound prompt plays again on
  Resume, its clock starting after it. A timed session opened again after the
  app was closed waits for Resume too. The clock also stops while the Stop
  question is up. A call that only shows as a banner does not take the app off
  the screen, so it does not pause it; the button is for that.

## Sounds

Added 2026-11-04 (eb: "keep separate for now. add support for sound"; see the
study below). A side is text or a file, and the file is a picture or a sound by
its extension (`model/Media.kt`). The engine's rules were already about files,
not pictures: a file can't be typed, and two tiles or choices showing the same
file belong together. So sound needed no new rules, only storage, playing and
screens. In stored quizzes the fields are still named `imageA`/`imageB`.

- **Formats:** MP3, AAC (`.m4a` or raw ADTS), Ogg Vorbis, WAV and FLAC, all of
  which Android 8 and 9 play. A sound is stored as it is, under the extension
  its first bytes show (`data/Sounds.kt`), so a file that isn't sound is
  refused when it is added, not when it fails to play.
- **Where sounds come from:** zips (`!name.mp3`), and in the card editor
  *Use a sound*, which picks an audio file. No recording: that would need the
  microphone permission (a Data safety answer on Play).
- **Playing** (`ui/SoundPlayer.kt`, the only file that uses Android's media
  classes): one sound at a time, ducking other
  apps' audio briefly. A prompt that is a sound plays by itself when the card
  shows, and its large button stops it or plays it again. The answer timer
  starts when that first playing ends, so a long sound doesn't count against
  you. Sounds stop when the app goes to the background, and the volume keys set
  media volume.
- **On the desktop** (its own `ui/SoundPlayer.kt`) sounds play through Java
  Sound, which comes with the Java runtime but reads only uncompressed sound:
  WAV plays (the Morse sample included). MP3 plays through JLayer (javazoom
  1.0.1, LGPL 2.1, shipped unchanged as its own jar), a pure-Java decoder of
  every MP3 rate, which matches ffmpeg within 48 dB on all 1,050 sample
  sounds. javamp3 (MIT) was tried first and dropped: its `decodeFullyInto`
  stops after one frame, and read in full it put stretches of noise into 718
  of the 1,050. AAC, Ogg Vorbis and FLAC are stored and exported as on the
  phone, but report that they can't play there. Playing them would take a
  decoder library per format, or JavaFX.
- **A card can be two files** (a sound and a picture): typing can't ask it,
  Pick and Match can. The editor no longer limits a card to one picture.
- **Sample:** *Morse code*, 26 letters as tones made by `tools/samples/morse.py`
  (no outside source to credit; 13 KB). Hear the letter and type it; see the
  letter and pick its sound; pair sounds with letters.

### After the answer

Added 2026-11-13 (eb: sound to picture "would be nice, but would also like to
be able to see the spelling ... perhaps after the choice"; of the options
offered, eb took listening quizzes as they are plus this). A side can carry
what shows only once the card is answered, so it never gives the answer away:

- **A file's text:** a picture or a sound side may also have text, the word
  it says or shows (`Card.a`/`b` beside `mediaA`/`mediaB`). The prompt and the
  choices show the file alone; typing still never asks for a file side.
- **A sound for after the answer:** a side shown as text or a picture may
  have a sound (`Card.soundA`/`soundB`), the word spoken.
- **The whole card after a right answer** (`ui/AfterAnswer.kt`): in Type and
  Pick, a card with either shows both sides whole (picture, sound, text)
  before the next card, with a button for each sound. Next, Back or Enter
  goes on, and the next card's clock starts then. A card with neither goes
  straight on, as before. Speed mode never stops for it (it is about
  recognizing fast). In Match, a right pair shows it on its two tiles (a
  sound's word, a picture's text) for half a second before the tiles go
  (`PAIR_SHOWN_MS`); another pair made meanwhile ends that early. (At first
  the words went in the hint line, where eb found they stayed on into the
  next block.)
- **Play the sound after the answer** (`QuizSettings.soundAfter`, per quiz,
  off by default): when on, that card's sound plays by itself, the answer
  side's, else the prompt side's, and in Match a pair's. The switch shows in
  Type, Pick and Match settings of a quiz that has such sounds
  (`Quiz.hasSoundAfter`). Added 2026-11-14: at first the sound always played,
  and eb, picking either way in *Children's books verb pictures ERNIE*, wanted it
  optional, default off, with playing by hand still there. A sound that is
  the prompt (a listening quiz, Morse) still plays by itself: it is the question.
- **Once only:** a sound that plays by itself (a prompt's, and with the switch
  on the whole card's or a pair's) plays once per card. Turning the phone
  rebuilds the screen, and used to play it again each time (`PlayOnce`
  remembers it across that).
- **In a zip:** text after a file's name is its text, and a sound's name
  last on a side is the sound for after the answer: `!hand.mp3 die Hand`
  (hear it, its word after), `die Hand !hand.mp3` (the word, spoken after),
  `!hand.webp die Hand !hand.mp3` (all three). Names are matched against the
  zip's files, so they may hold spaces (`engine/QuizFiles.kt`, `parseSide`).
  Versions before this one read such a side as text.
- **Editing:** a picture or sound side has a text field for its text, and a
  text or picture side a button for a sound after the answer.
- **Samples** (`tools/sounds`, `samples` step, on the zips `tools/wordlists`
  builds): every picture quiz speaks the word after the answer, and Core's
  own pictures also give *Core listening ERNIE* (hear the word, pick its
  picture, then see it written) and *Core dictation* (hear it, type it), each
  also for verbs. The sounds are MP3, 32 kHz mono at 40 kbit/s, about 4 KB
  a word.

### Peek

Added 2026-11-14 (eb: quizzes of pictures and German, or German sounds and
pictures, have no English, and it "would be nice to have the option to show"
it). Of the options offered (English after the answer, a translation field,
a peek before answering), eb took the peek only, one that "rejects the
answer (marks as a fail)", with two conditions: no English showing up by
itself, and nothing breaking the flow of a quiz.

- **A card's hint** (`Card.hint`) shows only on request. The picture, listening
  and dictation samples carry the English of their German word there, from
  the reviewed word lists (`tools/wordlists`, `nouns.tsv`/`verbs.tsv`).
- **Type and Pick:** a card with a hint has **Peek**, under the prompt in
  Type and beside the line above the choices in Pick. A tap shows the hint in
  the button's place, the same height, so nothing moves (a long hint wraps and
  takes the height it needs); what is typed stays,
  the field keeps the keyboard, and the clock runs on. Nothing else happens:
  no dialog, no extra screen. Speed mode has no Peek.
- **Match:** in a quiz with hints, Peek sits beside the line at the top and
  acts on the picked tile: the hint shows under that tile (only that one, so
  its partner is not marked), and the tile stays picked. With nothing picked,
  or the picked tile's hint already showing, Peek is greyed out.
- **The cost:** the card counts as missed, as after a wrong answer or pair,
  however it is then answered: it comes back next round, is not right the
  first time, and its level drops (`engine/Session.kt` `peek`, `engine/Match.kt`
  `peekTile`). One miss per card, however often it is peeked at; peeking at a
  Match filler costs nothing, since fillers are not scored. Peeks count in the
  summary's misses. The hint is gone when the card comes back.
- **After the answer:** the whole card after a right answer (Type and Pick)
  has Peek too, at no cost, since the card is already answered (eb,
  2026-11-14: "also want peek on the pick right page"); nothing shows the hint
  by itself there either. A pair just made in Match shows none.
- **In a zip:** a side may end with the hint, " ?" and then the hint, which
  starts with a non-space: `!noun-Hand.webp ?hand`, `!hand.mp3 die Hand ?hand`.
  A "?" ending a word ("Wer ist das?") or standing alone stays text. Export
  writes it at the end of side A, and a quiz with hints but no pictures or
  sounds is exported as a zip so the hints survive (plain .qzx has no room for
  them). Versions before this one read "?hand" as part of the side's text,
  shown after the answer, so the app is updated before its samples.
- **Editing:** the card editor has a Hint field.
- **Updating a sample** keeps the progress of its cards, since a card's hint,
  like a file's text, is not part of what identifies it.

### Looking back

Added 2026-11-15 (eb: "relook at a word or set of words I already
dismissed", then: look only, "sounds and peek should be active and not count
against"). Not an undo: nothing done is taken back, and nothing done while
looking counts.

- **Where:** the clock-and-arrow button in the top bar of Type, Pick, Speed
  and Match sessions, once a card has gone by. It opens over the quiz, which
  waits as it was: what is typed, a picked tile, and the clock, which stops
  meanwhile (as for a report).
- **What:** the last 10 cards the session moved past (`LOOK_BACK`,
  `UiState.seen`): answered in Type and Pick, gone by in Speed, both cards of
  a right pair in Match. The last one shows first, whole, as after an answer
  (prompt side first); Earlier and Later step through them. Its sound buttons
  play, and Peek shows its hint for nothing. The flag reports an issue with
  the card shown ("…, looking back").
- **Not kept:** the list belongs to the session and to the running app; a
  session picked up after the app was closed starts with none.

## Reading a text

Added 2026-12-06 (eb: "it would be nice to have the full text of the story
available to read, e.g. on 1.1b"). Of the options offered (a reader in the
app, pages on the download site linked from the quiz, an e-book), eb took
the reader.

- **A quiz can carry a text** (`Quiz.text`, a paragraph each): a workbook
  tab's third column, top to bottom, a paragraph a cell, blank cells left
  out (`textFromSheet`). The German reading samples carry their tales so, in
  today's spelling, each part's heading first (`tools/reading`).
- **Read the text** comes first on the page of a quiz that has one: read,
  then quiz. It opens the text, one paragraph after another, to scroll
  through and select (to copy a word or look it up). The top bar has the
  back arrow, the flag (reporting the screen as "Reading") and ⋮.
- **It opens where reading stopped:** Back keeps the paragraph then at the
  top (`Quiz.readAt`), saved with the quiz.
- **Samples:** the text is part of a tab's fingerprint (`sheetVersion`), so
  a changed text offers an update, which replaces it and keeps the place. A
  tab with no text keeps the fingerprint it always had.
- **Export carries it** (2026-12-07, eb: "make export carry the text too"):
  plain .qzx has no room for it, so a quiz with a text exports as a zip,
  the text beside the .qzx as a .txt file of the same name, a paragraph
  after each blank line. Import reads it back; a .txt made by hand works
  too, its wrapped lines joined into paragraphs (`parseText`). The place
  reached in the text is not exported, like the statistics.
- **Not yet:** the app cannot edit a text.

## Report an issue

Added 2026-11-14 (eb: a way to say when a pair's voice or picture is wrong,
"invisible to the user", no GitHub issues, nothing of our own on the
internet). Reports go to a Google Form in the background; the user never
sees the form (`data/Reports.kt`).

- **Where:** the flag in the top bar of Type, Pick, Speed and Match sessions
  and of the whole card after an answer opens *Report an issue*: a short list
  of what is wrong (picture, sound or voice, word or spelling, English hint,
  these don't belong together, something else; the hint only in a quiz with
  hints) and, for now, a note. Send closes it with a message; the quiz carries
  on as it was, and a timed card's clock stops while the dialog is open.
  The keyboard can cover Send (on eb's Android 9 phone the dialog does not
  shrink for it), so Done on the keyboard puts it away, as does choosing from
  the list.
- **Every screen** has the flag and the ⋮ menu, which always ends in About
  (eb's report, 2026-12-05: "flag as well as ⋮ → About on every page"). On a
  screen with no cards on it (the quiz list, a quiz's page, the sample
  library, a summary, Speed between levels, a quiz's text) the flag reports the screen:
  *Something else*, chosen already, and the note, with the screen's name as
  the Mode ("Quiz list", "Quiz page", "Sample quizzes", "Summary", "Speed
  level", "Reading", `ReportScreen`), the quiz if one is open, and "(none)" for what it
  has no answer to, rather than an empty answer the form might refuse. Once
  notes are off, such a report says only which screen it came from. In a
  session About stops a timed card's clock, as the report dialog does; the
  flag stays hidden while paused, but ⋮ does not. A session's summary also
  has the back arrow, which goes back to the quiz as OK and Back do (eb's
  report, 2026-12-01).
- **What goes with it** (questions of the form, `REPORT_FIELDS`): Problem,
  Note, Quiz (name, and a sample's file and version), Mode ("Pick A → B, round
  1"), Cards, App (version name and code) and Device (Android version and
  API level, maker and model; on the desktop the OS, its version and the
  processor, and Java). Cards lists what was on screen, each card by its number
  in the quiz (a sample's cards are numbered in the file's order) and both
  sides, files as [picture] and [sound]: in Type the card asked, in Pick also
  its choices in screen order (the sound choice played last marked, the
  ruled-out and the right one noted), in Match a picked tile first, the last
  pair made, then the tiles still on screen by column and place, after an
  answer the card shown. That is enough to find a sample's picture or sound in
  `tools/pictures` and `tools/sounds`, by the word it goes with.
- **Notes for now:** the note is there to learn what the list should hold;
  before the app goes public `REPORT_NOTES` turns it off, so the form takes
  only the list's answers and the app's own text.
- **The form:** Google Forms, made by eb, with short-answer questions named
  as in `REPORT_FIELDS` (Cards and Note paragraphs), not collecting email
  addresses or needing a sign-in. Its pre-filled link, each question answered
  with its own name, goes in `REPORT_FORM_LINK`; the app finds the questions'
  entries from it and posts to the form's formResponse address. The link is in
  every build anyway (anyone could find it in the app), so it is in the repo:
  the form takes only text into eb's sheet, and can be closed or replaced.
  An empty link makes reports wait.
- **Offline:** a report that can't be sent waits on the phone
  (`reports.json`, `QuizStore.loadReports`); the message says it was saved
  rather than sent. It goes, oldest first, with the next report, as soon as
  the network reaches the internet (Android says so: `MainActivity`'s network
  callback, `QuizViewModel.online`), every minute while the app runs (a Wi-Fi
  with no way out, or a form that can't be reached), and when the app starts.
  Nothing tries while the app is closed (eb, 2026-11-15, after a report made
  offline stayed put when the Wi-Fi came on). When reports that had to wait have
  gone, a message says so ("2 saved reports sent. Thank you."), also after the app
  was closed in between (eb's report, 2026-12-26). On a screen without messages (a
  summary, a text to read) it waits for the next one that has them.
- **Play:** reports are data the app sends, so Data safety lists them as
  user-initiated (app activity: other user-generated content; app info and
  performance: other), sent only when the user taps Send, and the privacy
  policy says so. Watching the network takes `ACCESS_NETWORK_STATE`, a normal
  permission (granted at install, no prompt, nothing collected).

## Due counts

The quiz list shows what is due in each mode, Type and Pick both ways (→ is
A → B, ← is B → A): "14 cards · Type →14 ←3 · Pick →2 ←✓1 · Match ✓2". On the
quiz page the mode chips carry the counts for the current direction, and the
direction chips carry the selected mode's count for each direction, so every
count is one glance away without extra rows (chosen with eb).

- **A check carries a level.** When nothing is due, "✓2" says every card that
  mode and direction can ask is at level 2 or more (`Quiz.progress`, the lowest
  level among them). So a quiz cleared at threshold 1 reads differently from one
  cleared at 2, though both are done at their threshold.
- **Nothing to ask, nothing shown.** A direction no card can be asked in is left
  out of the list line (pictures on side A: "Type →6", with no ←), and its chip
  shows just its label. Picking and matching can ask any card with both sides.
- **Cards per level.** Between the direction chips and the threshold, one line
  counts the cards at each level for the selected mode and direction:
  "Level 2: 10 · 3: 4" (`Quiz.levels`). Once everything is at level 2, it shows
  what raising the threshold to 3 would ask (10 cards). Levels can be negative,
  since a card's misses are subtracted (see the level rule above).
- Counts and levels follow the range; due counts also follow the threshold. The
  cards-per-session cap only limits what the Start button takes.

## Languages

Added 2026-12-05 (eb: the app "is all in english. we should make it
multilingual", German first, then French and Spanish). eb chose a language
picker in the app, since the S8+'s Android 9 has no per-app language setting,
and German with du or Sie as the user's choice.

- **⋮, Language…** lists System language, Deutsch (du), Deutsch (Sie), English,
  Español and Français, each named in itself. The entry keeps the English word in
  every translation ("Sprache (Language)…"), so a language picked by mistake can
  be undone. A pick shows at once and is kept in the data folder's `language`
  file (`data/Language.kt`), so it follows the quizzes to a new phone.
- **System language** follows the phone or computer; one Quiz has no
  translation for gets English.
- **du and Sie are two locales.** `values-de` speaks with du; Sie is the tag
  `de-XF`, whose `values-de-rXF` holds only the dozen strings that speak to the
  user. Android looks in a region's folder first, then in the language's, so the
  rest comes from `values-de`. XF is a private-use region code (ISO 3166 keeps
  XA to XZ for private use; Android's pseudolocales take XA and XB), so no phone
  set to German gets Sie by chance. A BCP 47 variant (`values-b+de+formal`) was
  tried first: aapt2 compiles the folder but cannot link it ("invalid locale
  'de-'").
  French speaks with vous and Spanish with tú, as apps usually do.
- **On Android** the choice wraps MainActivity's context (`ui/Language.kt`), and a
  change recreates the activity, keeping the view model, whose messages come from
  the same wrapped context. The app bundle keeps every language
  (`bundle.language.enableSplit = false`); Play would otherwise install only the
  phone's own.
- **On the desktop** the choice is the default locale, set before the window
  opens; a change sets it again and composes the screens afresh around the same
  view model (`desktop/quiz`'s `ui/Language.kt`, `InAppLanguage`).
- **Not translated:** the quizzes themselves (the samples' names, groups, cards
  and hints are content), the download site, and issue reports, which are sent in
  English (the problem categories are translated on screen only).

## On the desktop

eb asked for Quiz on macOS (14 and newer, Intel and Apple silicon), with Windows
and Linux too, keeping the Android app as it was: the desktop app runs alongside
it rather than replacing it.

- Same rules, screens and files: the desktop app is built from the Android app's
  code. A quiz exported on one opens on the other; progress is not synced.
- Quizzes live in the system's application data folder: macOS
  `~/Library/Application Support/Quiz`, Windows `%APPDATA%\Quiz`, Linux
  `~/.local/share/quiz`.
- Escape is Back, with the same rule: a running session cannot be left, and
  closing the window keeps it for next time, as on the phone.
- Wording that speaks of tapping has desktop text in `desktop/quiz/src/main/res`,
  in every language (`DesktopWordingTest` checks).
- Only WAV and MP3 sounds play on the desktop (see Sounds).
- A timed session pauses when the window loses focus, as the phone's does when
  the app leaves the screen (see Speed mode, Pausing).

## Several fields per card: studied, not chosen

eb asked (2026-11-04) why a card can't hold text A, text B, a picture and a
sound together, and be quizzed in any pairing (sound to picture, picture to
text, text to text, and so on), even when some cards lack some fields. Three
designs were compared on user experience, dataset upkeep and code:

- **Separate (chosen for now):** quizzes stay two-sided. A word list with
  pictures and sounds becomes several quizzes (picture/word, sound/word,
  word/meaning).
- **Pairings:** one quiz of multi-field records; the quiz page picks a prompt
  field and an answer field.
- **Views:** a deck of multi-field records, where each pair of fields shows up
  as its own quiz and behaves like today's two-sided quiz (Anki's notes and
  card templates work this way).

What we found:

- **Holes are easy in any design:** a pairing asks only the cards that have
  both fields, and typing also needs a text answer. That is the rule already
  used for pictures.
- **Pairings was dropped.** Four choices before a session starts, up to 24
  level records per card (5 then; 7 since Speed mode), due counts that can't
  all be shown, and every engine keyed by field pair instead of direction.
- **Separate or Views turns on dataset upkeep.** Generated lists are fixed
  once in the generator and rebuilt, so duplicate quizzes cost little.
  Hand-built picture and sound datasets drift across sibling quizzes, which
  Views avoids by keeping one record per item.
- **Views can come later without loss:** a two-sided quiz is a two-field deck
  with one view. Keeping levels in a map keyed by mode and direction, instead
  of seven named fields, would make that step (and any new mode) cheaper.

## Code map

Quiz is three modules. The rules, file formats and storage are plain Kotlin in
`shared/quiz/` (package paths below, under `src/main/kotlin/io/github/ehb54/quiz/`),
used by the Android app (`apps/quiz/`) and the desktop app (`desktop/quiz/`). The
screens and view model are written once, in `apps/quiz/`; the desktop app compiles
them unchanged (see CLAUDE.md, Desktop apps).

| Path | What |
|---|---|
| `shared/quiz`: `model/Model.kt` | `Card`, `Stats`, `Quiz`, `QuizSettings`: data and the level/due rules |
| `shared/quiz`: `engine/Session.kt` | Session state machine: start, answer, show answer, rounds, confusion penalty; also pick mode |
| `shared/quiz`: `engine/Match.kt` | Match sessions: blocks of tile pairs, rounds, scoring, fillers |
| `shared/quiz`: `engine/Speed.kt` | Speed runs: levels, their results, the tightening time limit, continuing |
| `shared/quiz`: `engine/Stopwatch.kt` | The answer clock, which stops while paused |
| `shared/quiz`: `engine/Answers.kt` | Forgiving answer comparison |
| `shared/quiz`: `engine/QuizFiles.kt` | `.qzx` and `.zip` reading and writing |
| `shared/quiz`: `engine/Spreadsheet.kt` | `.xlsx` reading |
| `shared/quiz`: `engine/Samples.kt` | The sample catalog: its format, and building it from the sample files |
| `shared/quiz`: `engine/Groups.kt` | Groups: a sample's group, what a group holds, search and filters |
| `shared/quiz`: `engine/Quizzes.kt` | All the quizzes by name, found by id or by sample without walking the list |
| `shared/quiz`: `data/QuizStore.kt` | JSON files in app storage, written atomically |
| `shared/quiz`: `model/Media.kt` | Whether a side's file is a picture or a sound |
| `shared/quiz`: `data/Sounds.kt` | Recognizing and storing sounds |
| `shared/quiz`: `data/SampleLibrary.kt` | Fetching the catalog and sample files from the download site, with an offline cache |
| `apps/quiz`: `data/Images.kt` | Storing and loading pictures (Android's BitmapFactory; `desktop/quiz` has its own, with Skia) |
| `apps/quiz`: `ui/SoundPlayer.kt` | Playing sounds (Android's media classes live here only; `desktop/quiz` has its own, with Java Sound and JLayer for MP3) |
| `apps/quiz`: `ui/AfterAnswer.kt` | The whole card after a right answer, when it holds more than the question showed |
| `apps/quiz`: `ui/Paused.kt`, `ui/Away.kt` | Pausing a timed session; noticing the app has left the screen (`desktop/quiz` has its own `ui/Away.kt`: the window losing focus) |
| `apps/quiz`: `ui/Clipboard.kt` | Putting a card's text on the clipboard (`desktop/quiz` has its own, with Java's clipboard) |
| `apps/quiz`: `ui/QuizViewModel.kt` | Screen state; every change is saved on one disk thread, in order |
| `apps/quiz`: `ui/Language.kt`, `ui/LanguageDialog.kt` | The language chosen in the app, and its dialog (`desktop/quiz` has its own `ui/Language.kt`); the choice is saved by `shared/quiz`'s `data/Language.kt` |
| `apps/quiz`: `ui/Browse.kt` | Groups on screen: search and filters, group rows, the Move to group dialog |
| `apps/quiz`: `ui/Titles.kt` | The titles in the top bars, a quiz's or a group's; a tap shows them whole |
| `apps/quiz`: `ui/SessionProgress.kt` | A session's progress bar and percentage, under its top bar |
| `apps/quiz`: `ui/FitTiles.kt` | The text size and row heights that show Match tiles and Pick choices whole |
| `apps/quiz`: `ui/*Screen.kt`, `ui/CardEditor.kt` | Compose screens (`ui/SpeedScreen.kt`: Speed mode's results between levels; `ui/ReadingScreen.kt`: a quiz's text) |
| `desktop/quiz`: `Main.kt` | The desktop window; Escape is Back |
| `apps/quiz/src/main/assets/samples/` | Samples built into the app (small; they work offline) |
| `apps/quiz/samples/` | Online-only samples and `catalog.json`, which lists both kinds; published to the download site |

Tests follow the code: the rules' tests in `shared/quiz/src/test/`, the Android
UI tests (Robolectric) and `SampleCatalogTest` in `apps/quiz/src/test/`, and a
desktop UI test plus the picture and sound tests in `desktop/quiz/src/test/`.
Anything about how text is laid out is tested there too (`TileFitTest`, at the
S8+'s screen size): Robolectric's legacy graphics do not lay text out for real.
