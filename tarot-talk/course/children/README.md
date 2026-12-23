# Children and parenting astrology course
A complete topic course for students who finished the basic course. English is in `en/`, Hinglish in `hi/`: 43 chapters and 579 condition lines with points, special combinations and weighing.
- `data/`: made-up people and every calculated number. Rebuild with `PY=<python with pyswisseph> data/run.sh`. `data/check_sources.py <book folder>` compares every cited verse with the engine's rules.
- `en/facts.js`: tables printed with `%data`. `hi/facts.js` is a copy, so change both.
- Build: `cd ../kit && NODE_PATH=$(npm root -g) node make.js ../children/en` (or another book folder). PDFs go to `out/`, which is not committed. A file name with "-draft" means that the checker found something.
- `en-practice/`, `hi-practice/`: practice sheet book, 109 sheets with all answers. `practice/drills.js` calculates the questions and answers. Check them with `cd practice && node check.js | $PY check.py`.
- `en-quick/`, `hi-quick/`: quick notes. After the course is built again, run `quick-pages.py`, so that they point to the right pages. `fit.py` keeps one subject on one page.
- In conditions, `D7:L5` means the lord of house 5 of D7 itself, not the lord of house 5 of the birth chart.
- All readings are for 22 December 2026. Transit tables run to 2032.
- The practice book has 7 levels. The kit's `book.css` needs a colour step for the eighth side tab (`.tabs i:nth-child(8){--k:7}`).
- `LEDGER.md`: choices, corrections and what was left out.
