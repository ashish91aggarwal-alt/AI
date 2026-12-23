# Panchang and Muhurta course (complete, 46 chapters)

- `en/` and `hi/` hold the chapters. Edit these files, then build.
- Build: `cd ../kit; NODE_PATH=$(npm root -g) node make.js ../panchang/en` (use `hi` for Hinglish). A PDF without `-draft` in its name means that the checker is clean.
- Hinglish is made line by line from English with `../kit/translate.py`. The words are in `hi/words.json` and `hi-practice/words.json`. Its `check` command writes the Hinglish chapters again from that file, so change the words there.
- `gen.py` calculates the days, `facts.js` holds the tables that are used on more than one page, and `draw.js` draws the pictures.
- Each topic ends with `!together` (combined results), `!mistake` (common mistakes) and `!point` (points to remember). The builder prints the headings.
- Quick notes: `en-quick/` and `hi-quick/`. `01.txt` has one `@sec` for each topic, its reference tables, and a `%guide ch=N` line that prints the lists of the chapter from the full course. Build the course first, because the build writes `pages.json`, which gives the page numbers. Chapters 40, 44, 45 and 46 are practice, client and reference chapters and are left out (`guideSkip` in `book.json`).
- Everything needs the kit of pull request 63, with `clients.js`.
- Remedies: a `!rem` line in a chapter gives one numbered remedy. There are 42. `%remedyset` prints all of them in the quick notes, and a client can only get remedies from this set.
- Clients: `44-clients.txt` holds six complete consultations. Their birth data are in `charts/people.json`, and the kit's `charts.py` makes `charts/charts.json` and `score.json` from it. The day of the sessions is `today` in each `book.json` and `_today` in `people.json`.
- The numbers in `%reading ... rows=` follow the order of the lists in the book, and not the order in the `list=` part.
- Practice book: `en-practice/` and `hi-practice/` hold the pages. `practice/` holds the made-up people, their days and the sheets with calculated answers (`drills.js`, both languages).
- After a change in `facts.js`, `draw.js` or `practice/`, build both languages again.
- Method: Lahiri zodiac, a day starts at sunrise, 24-hour times. The festival dates come from the calculation in this folder and not from `engine/festivals.py`, whose 2027 dates are wrong or missing for several festivals.
- `LEDGER.md` lists the mistakes that were found and fixed.
