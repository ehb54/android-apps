# GA 136 quiz

Questions and answers, in English, on Rudolf Steiner's ten Helsinki lectures of
April 1912, *Spiritual Beings in the Heavenly Bodies and in the Kingdoms of Nature*
(GA 136): 26 to 30 per lecture. `build.py` makes them the online sample
`apps/quiz/samples/GA 136 Spiritual Beings.xlsx`, one tab and so one quiz per lecture.

- **Source:** the English edition on the Rudolf Steiner Archive,
  https://rsarchive.org/Lectures/GA136/English/SBC1981/SpiBei_index.html, whose
  terms the quiz uses ("Spirits of the Rotation of Time"). The translation is not
  ours to copy: questions and answers are in our own words, never its sentences.
  They ask what the lectures say; they do not judge it.
- **`lecture-NN.tsv`:** question, answer, and the paragraph(s) of the lecture the
  answer comes from (counting the page's text paragraphs from 1). The paragraphs
  are for checking and stay out of the workbook.
- **Answers must not overlap within a lecture.** Pick offers other cards' answers
  from the same quiz as the wrong choices, so no answer may also be right for
  another of the lecture's questions, under another name or as a part of it ("the
  Thrones" and "Spirits of Will": one card). Short answers, worded alike where they
  can be, so that the form of an answer does not give it away.
- **After a change:** run `build.py`, then regenerate the catalog (the command is in
  `SampleCatalogTest`'s comment). A card whose question or answer changes starts
  again without its progress.
