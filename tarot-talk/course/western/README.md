# Western astrology course
Independent course for students who finished the basic course. Theme "western", 41 chapters in 7 parts, with quick notes and a practice sheet book.

| Folder | Book | Pages |
| --- | --- | --- |
| `en/`, `hi/` | Main course, English and Hinglish, 637 condition lines | 324, 338 |
| `en-quick/`, `hi-quick/` | Quick notes | 19, 20 |
| `en-practice/`, `hi-practice/` | Practice sheet book: 122 sheets, three tests, full answers, blank forms | 281, 284 |

- `west.py` calculates everything with the tropical zodiac and Placidus houses: charts, aspects, transits, progressions, solar returns, eclipses. It is separate from the Vedic engine and shares no scores with it. Results are in `data/` (main course) and `data-practice/` (24 made-up practice people).
- `parts.js` draws the wheels and aspect grids. `facts-lib.js` turns the results into tables. `drills-lib.js` makes the practice sheets with their answers from the same lists the student reads. All three hold both languages.
- `codes.json` and `wcond.js` test each condition line of the subject lists against a chart, so a weighing table in the book cannot disagree with the list.
- Build: `cd ../kit; export NODE_PATH=$(npm root -g); node make.js ../western/<folder>`. PDFs go to `out/`, which is not committed. A clean build has no `-draft` in the file name.
- English is the master. Hinglish is made line by line with `kit/translate.py` (todo, apply, check), so change the English first.
- Every meaning names its book (Lilly, Leo, Robson, Carter, Llewellyn George, Heindel, Ptolemy) or carries the label "Modern practice". The words are our own.
- Transits run through 2027 and 2028 for the example charts, and sky dates through 2031. Remake the data before printing later editions.
- Finished PDFs: `/mnt/project-files/astro-course/western-course/`.
- `LEDGER.md` lists the mistakes found and the check for each.
