# Career astrology course (Tarot Talk By Sakshi)
Independent course for a student who has done the basic course: a main book (39 chapters in 7 levels), a quick guide and a practice sheet book, each in English and Hinglish.

| Part | Text | Build |
| --- | --- | --- |
| Main book | `en/*.txt`, `hi/*.txt`, line for line the same | `node ../kit/make.js en` or `hi`; one part only: `node ../kit/make.js hi 5-8 part` |
| Quick guide | `quick-src.txt` (`E:` English line, `H:` Hinglish line, `<< 05 \| anchor` copies a table from the main book, `{c12}` is the page of Chapter 12, `%topic 12` opens the section of Chapter 12, prints the lines below it and then everything of that chapter with `%guide`) | `node ../kit/make.js en > /tmp/full-en.log; python3 quick.py en /tmp/full-en.log; node ../kit/make.js quick-en`, the same with `hi` |
| Practice book | `practice-src.txt` (`E:` and `H:` lines, `%sheet level \| chapters \| minutes \| English title ## Hinglish title`) and `practice/drills.js` | `python3 practice.py; node ../kit/make.js practice-en; node ../kit/make.js practice-hi` |

- First: `export NODE_PATH=$(npm root -g)`. PDFs land in `out/`, which is not in git. A file named `-draft` means that the checker found an error.
- Build the quick guide again after every change of the main book, because they print its page numbers. Do not edit `quick-*/00.txt` and `practice-*/00.txt`; they are made by the programs.
- Charts and dates: `people.json`, `charts.json`, `moments.json` (years, question moments, days). `python facts.py` (needs pyswisseph, numpy) writes `facts.json`. `check_examples.py` recomputes the example answers.
- The people of the practice book are in `practice/`: `python ../kit/charts.py practice; python3 ../kit/score.py practice; python facts.py practice`.
- `rules.py` holds all counting rules. Words of the tables are in `en/words.js` and `hi/words.js`, and the tables are made in `facts_lib.js`.
- Condition lists (`%list`, `!if`, `!combo`, `%reading`; format in `../kit/README.md`): 482 lines in the main book. The quick notes (`%guide`) and the practice book (`condmean`, `condfind`, `condweigh`, and `condgiven` in `practice/drills.js`) print them from the main book, so change a line only in `en/` and `hi/`. In `condgiven` and `%reading`, `rows=` counts the lines of a list, so check these numbers after adding a line to a list.
- Every chapter from 1 to 35 ends with `!together` (combined results), `!mistake` and `!point` lines. The quick guide prints them from the main book, so write a change only there. Chapters 36 to 39 are reference and stand in `guideSkip`.
- The build of the main book writes `en/pages.json` and `hi/pages.json`, which the guide needs. Build the main book first and commit both files.
- Remedies: Chapter 34 (`31.txt`) holds the complete fixed set, 42 `!rem` lines. No remedy may stand anywhere else. `%pick` uses their names, which are the same in both languages, and `%remedyset` prints them in the guide.
- Clients: Chapter 35 (`34.txt`) has nine consultations (`@client`) with nine parts each. Their dates in the text must agree with the tables of `%dashas`, `%gochar` and `%data`; check them after a change of a birth time.
- `facts.py` writes the true Indian day on which a slow planet changes its sign, the same day as `../kit/transits.json`.
- The remedy, client and list lines need the newest kit, with `clients.js` (pull request 63 or later). With an older kit the build stops.
- Writing rules: `../kit/RULES.md`; Hinglish word rules: `../kit/style-hi.json`. Changed facts: `LEDGER.md`.
- Transit tables run to 2032 and 2033; example windows cover 2027 and early 2028.
- Finished PDFs: `/mnt/project-files/astro-course/career-course/`.
