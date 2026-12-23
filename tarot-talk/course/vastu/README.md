# Vastu astrology course (complete, 35 chapters)

- `en/` and `hi/` hold the chapters. Edit these files, then build.
- Build: `cd ../kit; NODE_PATH=$(npm root -g) node make.js ../vastu/en 0-99 vastu-astrology-course-en` (use `hi` for Hinglish). A PDF without `-draft` in its name means that the checker is clean.
- `draw.js` draws the plans, grids and zones. `d4.py` works out the D4 charts. `facts.js` holds tables that are used on more than one page.
- `hinglish.py` was used once to join the line-by-line Hinglish draft with the English file.
- Quick notes: `en-quick/` and `hi-quick/`. `quick.py` prepares the pages. Build: `make.js ../vastu/en-quick 0 vastu-quick-notes-en`.
- Practice book: `en-practice/` and `hi-practice/` hold the pages. `practice/` holds the made-up people, their charts, the floor plans (`plans.js`) and the sheets with their answers (`drills.js`, both languages). Build: `make.js ../vastu/en-practice 0-14 vastu-practice-book-en`.
- Condition lists: chapters 2 to 28 end with `%list`, `!if` and `!combo` lines (699 in each language, format in `../kit/README.md`). Edit a line in `en/` and in `hi/` at the same place, and keep the order, because `%reading rows=`, `%drill homeweigh rows=` and the plan table `PLAN` in `practice/drills.js` name a line by its number.
- End of a chapter: chapters 1 to 28 close with `!together`, `!mistake` and `!point` lines (81 combined results in each language). Edit them only here; the quick notes copy them. When a condition line or its points change, correct the `!together` lines that use it.
- Quick notes: after the fast tables, every topic is `%guide ch=N`, which prints everything from that chapter. Build order: the full course (`0-99`, so that `pages.json` is written), `python3 quick.py en "<chapter starts>"`, the notes, `python3 quick.py pages en`, `quick.py en "..."` again, and the notes again. The same for `hi`.
- The practice book also prints lines from the main book, so build it after the course.
- After a change in `draw.js`, `facts.js` or `practice/`, build all six PDFs again.
- Remedies: chapter 29 (`29-remedies.txt`) holds the fixed set as 40 `!rem` lines (29.1 to 29.40, numbered by the kit). Keep the order and add nothing elsewhere: the map in chapter 29, the end of chapter 31 and the reports in chapter 30 name them by number.
- Consultations: chapter 31 (`31-clients.txt`) has five complete clients (`@client`). `clients.py` writes their charts to `charts/` (it joins the people of `../basic`; needs pyswisseph), `d4.py` works out the D4, and `clients.js` makes the tables done by hand (sunrise check, dasha balance, D4, coming transits) in both languages.
- The notes print the set and the clients with `%remedyset`, `%clientguide` and the two `%data` tables `remedies_29` and `clients_31` in `facts.js`.
- `LEDGER.md` lists the mistakes that were found and fixed.
