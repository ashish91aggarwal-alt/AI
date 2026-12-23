# Vastu astrology course (complete, 33 chapters)

- `en/` and `hi/` hold the chapters. Edit these files, then build.
- Build: `cd ../kit; NODE_PATH=$(npm root -g) node make.js ../vastu/en 0-33 vastu-astrology-course-en` (use `hi` for Hinglish). A PDF without `-draft` in its name means that the checker is clean.
- `draw.js` draws the plans, grids and zones. `d4.py` works out the D4 charts. `facts.js` holds tables that are used on more than one page.
- `hinglish.py` was used once to join the line-by-line Hinglish draft with the English file.
- Quick notes: `en-quick/` and `hi-quick/`. `quick.py` prepares the pages. Build: `make.js ../vastu/en-quick 0 vastu-quick-notes-en`.
- Practice book: `en-practice/` and `hi-practice/` hold the pages. `practice/` holds the made-up people, their charts, the floor plans (`plans.js`) and the sheets with their answers (`drills.js`, both languages). Build: `make.js ../vastu/en-practice 0-14 vastu-practice-book-en`.
- Condition lists: chapters 2 to 28 end with `%list`, `!if` and `!combo` lines (699 in each language, format in `../kit/README.md`). Edit a line in `en/` and in `hi/` at the same place, and keep the order, because `%reading rows=`, `%drill homeweigh rows=` and the plan table `PLAN` in `practice/drills.js` name a line by its number.
- The quick notes and the practice book print lines from the main book (`mainBook` in `book.json`), so build them after the course. After every course build run `python3 quick.py en "<chapter starts>"`, and the same for `hi`.
- After a change in `draw.js`, `facts.js` or `practice/`, build all six PDFs again.
- `LEDGER.md` lists the mistakes that were found and fixed.
