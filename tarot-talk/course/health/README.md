# Health Astrology course

- `en/` and `hi/`: chapter text 00 to 41, English and Hinglish. Keep both in step.
- `health.py` makes the chart facts (`charts.json`, `health.json`, `score.json`); `facts.js` turns them into tables.
- The builder is the shared course kit, which is not part of this folder. Copy `/mnt/project-files/astro-course/course-kit/` (kit and basic) beside this folder as `../kit` and `../basic`.
- Build: `export NODE_PATH=$(npm root -g); node ../kit/make.js en` or `hi`. A `-draft.pdf` means that messages are left to fix.
- Finished PDFs: `/mnt/project-files/astro-course/health-course/`.
- `hi/style.json` allows the words Shastra, Prashna and Gochar, because they are parts of book titles.
- Quick notes: `en-quick/`, `hi-quick/` (27 pages each; pages 17 to 27 take their lines from the lists of the main book). The page numbers in them point to the main book, so check them if the main book gets longer or shorter.
- Practice sheets: `en-practice/`, `hi-practice/`. `practice/people.json` holds the 24 practice people. Run `python health.py practice` after a change to it. `drills.js` makes the sums and answers in both languages.
- Build these like the main book, for example `node ../kit/make.js en-practice`.
- Condition lists: 986 lines (`!if`, `!combo`) in 104 `%list` blocks of the main book, the same in both languages. The format and the points are explained in `../kit/README.md`. The practice books (sets 7 and 8) and the quick notes read them, so change a line only in the main book.
- `LEDGER.md` lists the facts that changed after the first edition.
