# Health Astrology course

- `en/` and `hi/`: chapter text 00 to 42, English and Hinglish. Keep both in step.
- `health.py` makes the chart facts (`charts.json`, `health.json`, `score.json`); `facts.js` turns them into tables.
- The builder is the shared course kit, which is not part of this folder. Copy `/mnt/project-files/astro-course/course-kit/` (kit and basic) beside this folder as `../kit` and `../basic`.
- Build: `export NODE_PATH=$(npm root -g); node ../kit/make.js en` or `hi`. A `-draft.pdf` means that messages are left to fix.
- Finished PDFs: `/mnt/project-files/astro-course/health-course/`.
- `hi/style.json` allows the words Shastra, Prashna and Gochar, because they are parts of book titles.
- Quick notes: `en-quick/` (158 pages), `hi-quick/` (166 pages). First the working tables, then every chapter from 1 to 36 in the same order: conditions with points, special combinations, combined results, common mistakes, points to remember. `%guide ch=N` takes these and the page number from the main book, so build the main book first (it writes `pages.json`). The short tables above `%guide` in chapters 2, 19, 20, 32, 33, 34 and 36 are copies: change them in both places.
- Combined results, mistakes and points to remember (`!together`, `!mistake`, `!point`) stand at the end of each chapter of the main book. They need the course kit of PR 63 or later.
- Remedies: one fixed set of 56 `!rem` lines, 24 in the topic chapters and 32 in chapter 34. Never write a remedy outside these lines. The guide prints them with `%remedyset`.
- Chapter 38 has eight complete consultations (`@client`). Their birth details are in `clients.json`; run `python health.py` after a change to it. `facts.js` adds `balance_NAME` (first dasha by hand) and `gochar_NAME` (bindus of Saturn and Jupiter). The guide prints the clients with `%clientguide`. They need the kit with `clients.js`.
- Practice sheets: `en-practice/`, `hi-practice/`. `practice/people.json` holds the 24 practice people. Run `python health.py practice` after a change to it. `drills.js` makes the sums and answers in both languages.
- Build these like the main book, for example `node ../kit/make.js en-practice`.
- Condition lists: 986 lines (`!if`, `!combo`) in 104 `%list` blocks of the main book, the same in both languages. The format and the points are explained in `../kit/README.md`. The practice books (sets 7 and 8) and the quick notes read them, so change a line only in the main book.
- `LEDGER.md` lists the facts that changed after the first edition.
