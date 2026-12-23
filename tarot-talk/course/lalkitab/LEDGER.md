# Lal Kitab course: mistakes found and removed

| Where | Mistake | Fix |
| --- | --- | --- |
| Yearly table | Two printed copies differed in two rows | Both were typing errors; each row must hold 1 to 12 once, so the correct row could be found |
| Ch 15, 16, 17, 19, 20 | The look from house 8 to house 2 was used although the Sun, the Moon or Jupiter sat in 8 | Rule added to `lk.js`, texts corrected |
| Ch 17 | Geeta's Mars was called strong in house 4 | It is debilitated there |
| Ch 24 | Moon and Venus pair did not match the 1941 book | Text aligned with page 279 |
| Ch 34, 39 | Section 113 was credited to the 1940 book | It belongs to the 1939 book |
| Ch 28 | The word "adult" was used before it was explained | The lesson moved before the table |
| Ch 44 | Practice chart 2 was called Pisces rising | It is Aquarius rising |
| Ch 47 | Two subjects were mixed in one row | Row renamed "Length of a remedy" |
| Kit | Class names of the strips clashed with the house colours | Own class names |

Checks: `node lk.js NAME`, `node year.js NAME YEAR`, `node check.js en` (planet and house in the text against the drawn chart), and the kit's own checker. Every page was looked at as a picture.

## Hinglish edition

| Place | Mistake | Fix |
| --- | --- | --- |
| Ch 2 | "Lal Kitab chart" was used before it was explained | Sentence reworded |
| Ch 3 | The chart of step 2 still had English planet names | Names changed to Mangal, Chandra and so on |
| Ch 7 | The strength table was too wide for the page | Table of three pairs of columns |
| House drawings | A long caption squeezed the text beside the drawing | Caption shortened |
| Ch 27, 33, 36, 38 (English: Ch 14, 33) | Answers fell on the page after their questions | The practice starts on a new page |

Checks: `node pairs.js` (both editions have the same drawings, tables, sources and numbers line by line), a comparison of planet names line by line, `node check.js hi`, the kit's checker, and every page looked at as a picture.

## Second round: additions, quick notes and practice book

| Place | Mistake or gap | Fix |
| --- | --- | --- |
| Ch 16 | The act for the Moon in house 6 suggested a public water place, but page 300 of Goswami and Vashisth leaves this gift out | The act is now milk for the father |
| Ch 25 | Many popular lines about a planet in a house were not discussed | New section: every line was looked up in the 1941 book and in Goswami and Vashisth |
| Ch 31 | Short lists of six debts exist beside the nine debts of the 1952 book | New section compares them |
| Ch 32 | The rules about gifts that are left out were missing | New section with page 300 of Goswami and Vashisth |
| Ch 36, 19 | The line about a fault in the home temple was not answered | New section; the old chapters on Jupiter do not contain the line |
| Practice, sheet 60 | Saturn was used as a helper although it is exalted and so fixed | The reason is now the rule about exalted planets, Lal Kitab 1952, page 152 |
| Practice, sheet 66 | A remedy was given to Venus, whose result is fixed | The act goes to the Moon, which is always open to a remedy |
| Practice, sheet 61 | Mars in house 4 was called doubtful | It is debilitated and fixed, so its helper is used |
| Practice, Ekta | The birth time stood on the border of two signs | New birth time |

The answers of the drills are worked out by `drills.js` from `lk.js`, so they follow the tables of the book. `quick.sh en` writes the page numbers for the quick notes.

### Hinglish round

| Place | Mistake or gap | Fix |
| --- | --- | --- |
| All chapters, words-hi.js, drills.js | Words from the refreshed word list were still old, such as sawaal, jawab, kismat, aadat, madad, kamzor | Replaced everywhere: question, answer, luck, habit, help, weak |
| Ch 16, 19, 25, 31, 32, 36 | The additions of the English edition were missing | Same additions, same sources |
| Practice, Set 5 | Moon chart was called Chandra chart | Moon chart, as in Ch 29 |
| Practice, drills | Month and mahina were both used | Mahina everywhere |
| Practice, Sets 5 and 8 | Two planet names touched in the head of a narrow table | Smaller head in both editions |

### Hinglish condition lists

| Place | Mistake or gap | Fix |
| --- | --- | --- |
| Ch 4 to 40, Hinglish | The condition lists, special combinations and weighing were only in English | The same 611 conditions in the same order, with the same sources and points |
| Ch 9 and 10, Hinglish | Soya planet and doubtful result were explained here, although Ch 4 now uses them first | Explained in Ch 4, repeated as plain sentences here |
| Ch 25, Hinglish | Two old tables repeated the new list | Replaced by the list |
| Ch 11, 17, 18, 24, 32, both editions, and Ch 22 Hinglish | A list title stood alone at the end of a page | The title moves to the page of its list |

### Combined results, mistakes and points to remember

| Place | Mistake or gap | Fix |
| --- | --- | --- |
| Ch 4 to 34 and 36 to 40, both editions | The meaning of several conditions together was shown only in Ch 25 and in the full readings | A table of combined results at the end of each chapter, checked against the condition lines |
| Ch 1 to 40 and 43, both editions | Only Ch 3 had a table of common mistakes, and no chapter had points to remember | Common mistakes and points to remember at the end of each chapter. The old table of Ch 3 is replaced |
| Quick notes, both editions | The notes were grouped by table, and combined results, mistakes and points were missing | One place for each chapter, always in the order of the book, printed from the book itself |
| Quick notes, both editions | The page of the lesson was typed by hand | The build of the main book writes it |
| Quick notes, both editions | The extra notes beside 564 conditions stood only in the main book | They are printed as "Note" in both books |

## 23 December 2026: remedies and client consultations
| Place | Before | Now |
| --- | --- | --- |
| Whole course, both editions | Remedies stood in strips, tables and boxes without a common list | 187 numbered remedies (`!rem`) form one closed set. The quick notes print all of them, and every remedy box names its number |
| Ch 15 to 23, both editions | The act for each house was the last line of each strip and had no reason | One table of remedies after the strips, with the reason for each |
| Ch 36 to 40, both editions | Home and work had no remedies, the other topics had a few | Remedies for home, marriage, in-laws, work, money, children and fear |
| Ch 44, both editions | The course had two full readings and no transits or dasha beside them | Eight complete consultations. All tables come from `consult/facts.js`, the text from `consult/en.txt` and `consult/hi.txt` (`node consult/build.js en`) |
| Old Ch 44 to 47 | Practice charts, test, reference, books | They are now Ch 45 to 48 |
| Weighing (`cond/lists.js`) | A line that already says that the planet sleeps lost one more point for sleep | It is counted once |
| Weighing (`cond/lists.js`) | "The support is at least double" was printed when one side was 0 | "There is only support" or "There is only pressure" |
| Ch 44, table of transits | Sign changes were read at noon, so some stood one day late | They are read at the end of the day, as in the shared table of transits |
| Ch 44, Neel | Born on 14 March 2004, with the Sun at 0 degrees of Pisces | Born on 15 March 2004. The houses stay the same, and the basic dasha is now the Moon with Saturn |
| Ch 44, Rajesh | Born at 21:30, with the Moon in the last minutes of Capricorn | Born at 20:30. The houses stay the same, and the inner dasha is now Mars until 25 March 2027 |
