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
