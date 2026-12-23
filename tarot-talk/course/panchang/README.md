# Panchang and Muhurta course (complete, 43 chapters)

- `en/` and `hi/` hold the chapters. Edit these files, then build.
- Build: `cd ../kit; NODE_PATH=$(npm root -g) node make.js ../panchang/en` (use `hi` for Hinglish). A PDF without `-draft` in its name means that the checker is clean.
- Hinglish is made line by line from English with `../kit/translate.py`. The words are in `hi/words.json` and `hi-practice/words.json`. Its `check` command writes the Hinglish chapters again from that file, so change the words there.
- `gen.py` calculates the days, `facts.js` holds the tables that are used on more than one page, and `draw.js` draws the pictures.
- Quick notes: `en-quick/` and `hi-quick/`. `quick.py` prepares the pages and fills in the page numbers of the course, so build the course first.
- Practice book: `en-practice/` and `hi-practice/` hold the pages. `practice/` holds the made-up people, their days and the sheets with calculated answers (`drills.js`, both languages).
- After a change in `facts.js`, `draw.js` or `practice/`, build both languages again.
- Method: Lahiri zodiac, a day starts at sunrise, 24-hour times. The festival dates come from the calculation in this folder and not from `engine/festivals.py`, whose 2027 dates are wrong or missing for several festivals.
- `LEDGER.md` lists the mistakes that were found and fixed.
