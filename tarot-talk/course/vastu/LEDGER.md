# Vastu course: mistakes found and fixed

| What was wrong | Fix | Rule for next time |
|---|---|---|
| Start date 27 April 2028 was chosen because Akshaya Tritiya is famous. It fails the count from the Sun. | 5 May 2028, 1:00 to 2:30 PM, checked with Swiss Ephemeris. | Run every check on a date, also on a famous one. |
| A plant was suggested for Meera's Mercury, a testing planet for Leo rising. | Only cleaning in the north. | Look up supportive or testing before adding anything. |
| Kabir's time vote was counted as yes with one weak link. | Vote changed to no. | One link is weak, two help, three are strong. |
| Two claims in the chapter on disagreement had no source. | Removed. | No line about a book without a verse or page. |
| Headings such as "Check yourself" came twice. | The builder's own heading is used. | Do not type a heading before `??`. |
| Hinglish "door" meant both "main door" and "far". | "far" is always written "dur". | One spelling, one meaning. |
| Hindi planet names ran over the numbers in small charts. | Charts are larger and names smaller in the Hinglish edition. | View every chart page after a language change. |
| Charts typed by hand kept English planet names in Hinglish. | `hinglish.py` changes them. | Check charts typed by hand in both languages. |
| PDF files were committed. | `out/` is ignored. | PDFs go to the shared folder. |
| The north arrow covered door E1 and the north-east label on plans. | The arrow moves to the left corner for those plans. | View plans with doors in every corner. |
| A practice answer put a water pot in a room that is a toilet. | Nothing is added in a toilet or bathroom, only cleaning. | Read the room before the planet's task. |
| A practice answer rejected a day with a middle star count. | A middle count is kept, as in the course. | Test each answer rule against the course table. |
| The starting chart sheet had planets in places that cannot happen together. | The sheet uses a possible chart. | Mercury and Venus stay near the Sun, and the tithi must fit the Moon. |
| The Hinglish practice book used its own words for pit, tenant and middle. | It uses pit, kirayedar and beech ka, as in the course. | Search the main book for a word before using a new one. |
| Many condition lines only said "it is avoided". | Each line now says what it means for the home. | A condition needs a meaning, not only a verdict. |
| A practice sheet asked for D4 conditions that a chart cannot test, so its answer table was empty. | The sheet uses house 4 conditions. | Open the answer page of every new sheet. |
| The parts of a special combination were counted again when a plan was weighed. | The parts are left out of the sum. | A combination replaces its parts. |
| Some combined results used a sky that cannot happen, or counted one line twice. | The lines were changed and every sum was checked again. | Test a combined result like a real chart. |
| The quick notes left out combinations, combined results, mistakes and points of many chapters. | Every topic is printed from the main book with `%guide`. | Never write the notes by hand beside the course. |
| Nine small notes beside conditions (`~n`) were in the course but not in the quick notes. | They are now `~!`, "Please note", which both books print. | Use `~!` in a condition line, and compare the notes with the course by script. |
| Hinglish lines said "ka lord ko" and "ka lord ki". | They now say "ke lord ko" and "ke lord ki". | Before ko, ki, ke, se and par, write "ke lord". |
| Free corrections stood in several chapters without numbers, so a student could not see where the set ends. | Chapter 29 holds one fixed set of 40 numbered remedies, and the notes print it. | A remedy outside the numbers is never advised. |
| Two transit dates of Saturn were wrong in chapters 17 and 29 (now 30). | They are 20 October 2027 and 23 February 2028. | Take transit dates from the kit or from `clients.py`. |
| The row numbers of a shop reading followed the order in the line, but the kit counts lists in the order of the book. | The rows were counted again. | After a new `%reading rows=`, read the printed table. |
