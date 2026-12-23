# Panchang and Muhurta course: mistakes found and fixed

| What was wrong | Fix | Rule for next time |
|---|---|---|
| The engine's festival calendar gave wrong or missing dates for 2027. | The dates are calculated again here and compared with a published 2027 calendar. | Compare a calculated calendar with an outside one before printing it. |
| Star names covered the letters in the name-letter table. | Each row names the star once per column with a fixed width. | Look at every wide table in both languages. |
| "Chandra" covered the sign number in charts drawn for the shorter word "Moon". | Hinglish charts are larger, and small charts use smaller names. | View every chart page after a language change. |
| The practice book said lost, jodi and hisaab where the course says khoyi hui, pair and calculation. | The practice book uses the words of the course. | Search the main book for a word before using a new one. |
| The marks box on the tests showed only "50". | It now has a place for the date and says "Marks out of 50". | Read each box as a student who sees the page for the first time. |
| A few drills printed "undefined" as the name of a list. | The names are taken from the course lists. | Search the finished PDF for "undefined". |
| The Hinglish sheet heads broke the build when a range was written with "se". | The heads keep "to", which the builder reads. | Do not translate a word that the builder reads. |
| The quick notes left out most condition lists of the course. | The quick notes print every list from the course chapters with `%guide`. | Print the notes from the course, and do not write them a second time by hand. |
| The course had no combined results, common mistakes and points to remember at the end of a topic. | All 40 topics now have the three parts. | Check every topic for the full order before delivery. |
| The date readings of the clients showed the wrong lines, because the row numbers were counted in the order of the `list=` part. | The rows are counted in the order of the book. | Read every printed reading against the facts of the day. |
| The dashas and transits of the clients were printed for a day before their session. | `today` is set in `book.json`. | Check the printed date on a dasha page. |
| Only a few chapters had remedies, and nothing said where the set ends. | 42 numbered remedies, one page with the full set, and clients who only get remedies from it. | Add a remedy only as a `!rem` line. |
