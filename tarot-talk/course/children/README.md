# Children and parenting astrology course
A complete topic course for students who finished the basic course. English is in `en/`, Hinglish in `hi/`: 45 chapters and 579 condition lines with points, special combinations and weighing.
- `data/`: made-up people and every calculated number. Rebuild with `PY=<python with pyswisseph> data/run.sh`. `data/check_sources.py <book folder>` compares every cited verse with the engine's rules.
- `en/facts.js`: tables printed with `%data`. `hi/facts.js` is a copy, so change both.
- Build: `cd ../kit && NODE_PATH=$(npm root -g) node make.js ../children/en` (or another book folder). PDFs go to `out/`, which is not committed. A file name with "-draft" means that the checker found something.
- `en-practice/`, `hi-practice/`: practice sheet book, 109 sheets with all answers. `practice/drills.js` calculates the questions and answers. Check them with `cd practice && node check.js | $PY check.py`.
- `glance/en.txt`, `glance/hi.txt`: combined results (c), common mistakes (m) and points to remember (r) for chapters 1 to 42. `python3 glance.py en` (or `hi`) writes them at the end of each chapter, so edit the glance files and not the chapter ends.
- `en-quick/`, `hi-quick/`: quick notes with every topic of chapters 1 to 42, the set of remedies (`%remedyset`) and the clients (`%clientguide`). `%guide ch=N` prints the lists (with the whole meaning of every line), combinations, combined results, mistakes and points straight from the main book, so the two never differ. `00.txt` holds the working tables.
- Order after a change: `glance.py`, main book, `quick-pages.py`, quick notes. The main book writes `pages.json`, and the quick notes need it.
- In conditions, `D7:L5` means the lord of house 5 of D7 itself, not the lord of house 5 of the birth chart.
- All readings are for 22 December 2026. Transit tables run to 2032.
- The practice book has 7 levels. The kit's `book.css` needs a colour step for the eighth side tab (`.tabs i:nth-child(8){--k:7}`).
- `LEDGER.md`: choices, corrections and what was left out.
- Remedies: 30 `!rem` lines in `en/36.txt` are the only remedies of the course. Consultations take theirs with `%pick`, so nothing outside the set can be used.
- Consultations: chapters 41 and 42, eight clients with the kit's nine parts. `plan_`, `star_`, `antar_` and `gochar_` tables come from `facts.js`; `_sky` in `data/charts.json` holds the planets on the reading day.
