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
