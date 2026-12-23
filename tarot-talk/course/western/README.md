# Western astrology course
Independent course for students who finished the basic course. Theme "western", 46 chapters in 8 parts, with quick notes and a practice sheet book.

| Folder | Book | Pages |
| --- | --- | --- |
| `en/`, `hi/` | Main course, English and Hinglish, 660 condition lines, combined results, common mistakes and points to remember for every topic, a fixed set of 32 remedies and ten complete client consultations | 468, 484 |
| `en-quick/`, `hi-quick/` | Quick notes (the guide): every topic in short tables, the fixed remedy set and the ten clients in short | 174, 186 |
| `en-practice/`, `hi-practice/` | Practice sheet book: 122 sheets, three tests, full answers, blank forms | 281, 284 |

- `west.py` calculates everything with the tropical zodiac and Placidus houses: charts, aspects, transits, progressions, solar returns, eclipses. It is separate from the Vedic engine and shares no scores with it. Results are in `data/` (main course) and `data-practice/` (24 made-up practice people).
- `parts.js` draws the wheels and aspect grids. `facts-lib.js` turns the results into tables. `drills-lib.js` makes the practice sheets with their answers from the same lists the student reads. All three hold both languages.
- `codes.json` and `wcond.js` test each condition line of the subject lists against a chart, so a weighing table in the book cannot disagree with the list.
- Build: `cd ../kit; export NODE_PATH=$(npm root -g); node make.js ../western/<folder>`. PDFs go to `out/`, which is not committed. A clean build has no `-draft` in the file name.
- The build needs the course kit with `!together`, `!mistake`, `!point`, `%guide`, `!rem`, `@client`, `%remedyset` and `%clientguide` (pull request 63, file `clients.js`). Build the main books first, because the quick notes read the page numbers from `en/pages.json` and `hi/pages.json`.
- The quick notes have almost no text of their own. `%data ls_23` prints the chapter and page of the lesson, `%data qt_23` copies the meaning tables of the chapter (without tables about one made-up person, see WORKED in `facts-lib.js`), and `%guide ch=23` prints the conditions, special combinations, combined results, mistakes and points. A change in the main course reaches the notes with the following build.
- Remedies: Chapter 38 holds the only remedies of the course, 38.1 to 38.32 (ten planets, thirteen house subjects, nine time signals). Subject chapters and clients point to these numbers and add none of their own.
- Clients: Chapters 39 to 42. `%data mk_X` prints how a chart is made, `%data dt_X` prints the long period (progressed Sun) and the inner period (progressed Moon). Western astrology has no dasha, so these two take its place. All ten people are made up.
- The sums in `!together` lines were calculated from the points of the lists. If a list changes its points, change the sum too.
- English is the master. Hinglish is made line by line with `kit/translate.py` (todo, apply, check), so change the English first.
- Every meaning names its book (Lilly, Leo, Robson, Carter, Llewellyn George, Heindel, Ptolemy) or carries the label "Modern practice". The words are our own.
- Transits run through 2027 and 2028 for the example charts, and sky dates through 2031. Remake the data before printing later editions.
- Finished PDFs: `/mnt/project-files/astro-course/western-course/`.
- `LEDGER.md` lists the mistakes found and the check for each.
