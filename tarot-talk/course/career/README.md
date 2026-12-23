# Career astrology course (Tarot Talk By Sakshi)
Independent course for a student who has done the basic course: a main book (38 chapters in 7 levels), quick notes and a practice sheet book, each in English and Hinglish.

| Part | Text | Build |
| --- | --- | --- |
| Main book | `en/*.txt`, `hi/*.txt`, line for line the same | `node ../kit/make.js en` or `hi`; one part only: `node ../kit/make.js hi 5-8 part` |
| Quick notes | `quick-src.txt` (`E:` English line, `H:` Hinglish line, `<< 05 \| anchor` copies a table from the main book, `{c12}` is the page of Chapter 12) | `node ../kit/make.js en > /tmp/full-en.log; python3 quick.py en /tmp/full-en.log; node ../kit/make.js quick-en`, the same with `hi` |
| Practice book | `practice-src.txt` (`E:` and `H:` lines, `%sheet level \| chapters \| minutes \| English title ## Hinglish title`) and `practice/drills.js` | `python3 practice.py; node ../kit/make.js practice-en; node ../kit/make.js practice-hi` |

- First: `export NODE_PATH=$(npm root -g)`. PDFs land in `out/`, which is not in git. A file named `-draft` means that the checker found an error.
- Build the quick notes again after every change of the main book, because they print its page numbers. Do not edit `quick-*/00.txt` and `practice-*/00.txt`; they are made by the programs.
- Charts and dates: `people.json`, `charts.json`, `moments.json` (years, question moments, days). `python facts.py` (needs pyswisseph, numpy) writes `facts.json`. `check_examples.py` recomputes the example answers.
- The people of the practice book are in `practice/`: `python ../kit/charts.py practice; python3 ../kit/score.py practice; python facts.py practice`.
- `rules.py` holds all counting rules. Words of the tables are in `en/words.js` and `hi/words.js`, and the tables are made in `facts_lib.js`.
- Condition lists (`%list`, `!if`, `!combo`, `%reading`; format in `../kit/README.md`): 476 lines in the main book. The quick notes (`%listtop`) and the practice book (`condmean`, `condfind`, `condweigh`, and `condgiven` in `practice/drills.js`) print them from the main book, so change a line only in `en/` and `hi/`. In `condgiven` and `%reading`, `rows=` counts the lines of a list, so check these numbers after adding a line to a list.
- The index on the first pages of the quick notes has page numbers typed by hand. Check them when a page is added.
- Writing rules: `../kit/RULES.md`; Hinglish word rules: `../kit/style-hi.json`. Changed facts: `LEDGER.md`.
- Transit tables run to 2032 and 2033; example windows cover 2027 and early 2028.
- Finished PDFs: `/mnt/project-files/astro-course/career-course/`.
