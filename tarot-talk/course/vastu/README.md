# Vastu astrology course (complete, 33 chapters)

- `en/` and `hi/` hold the chapters. Edit these files, then build.
- Build: `cd ../kit; NODE_PATH=$(npm root -g) node make.js ../vastu/en 0-33 vastu-astrology-course-en` (use `hi` for Hinglish). A PDF without `-draft` in its name means that the checker is clean.
- `draw.js` draws the plans, grids and zones. `d4.py` works out the D4 charts. `facts.js` holds tables that are used on more than one page.
- `hinglish.py` was used once to join the line-by-line Hinglish draft with the English file.
- Quick notes: `en-quick/` and `hi-quick/`. `quick.py` prepares the pages. Build: `make.js ../vastu/en-quick 0 vastu-quick-notes-en`.
- Practice book: `en-practice/` and `hi-practice/` hold the pages. `practice/` holds the made-up people, their charts, the floor plans (`plans.js`) and the sheets with their answers (`drills.js`, both languages). Build: `make.js ../vastu/en-practice 0-14 vastu-practice-book-en`.
- After a change in `draw.js`, `facts.js` or `practice/`, build all six PDFs again.
- `LEDGER.md` lists the mistakes that were found and fixed.
