# Finance astrology course
Independent course for students who finished the basic course. Theme "finance", 35 chapters in 6 levels, with quick notes and a practice sheet book.

| Folder | Book | Pages |
| --- | --- | --- |
| `en/`, `hi/` | Main course, English and Hinglish | 342, 363 |
| `en-quick/`, `hi-quick/` | Quick notes | 115, 121 |
| `en-practice/`, `hi-practice/` | Practice sheet book: 136 sheets in 15 sets, three tests, full answers, 7 blank forms | 279, 282 |

- Both languages of a book use the same charts, the same facts and the same sheet numbers.
- `more.py` makes the money facts (periods, transits, points, D4, house groups) for the made-up people. Results are in `en/`. The practice people are in `practice/`, and none of them appears in the main course.
- `facts.js` turns the facts into tables. `words-en.js` and `words-hi.js` hold every table word. `drills.js` makes the practice sheets together with their answers, so an answer never has to be typed twice. `quick.js` makes the quick note tables.
- Build: `cd ..; export NODE_PATH=$(npm root -g); node kit/make.js finance/<folder>`. PDFs go to `out/`, which is not committed. A clean build has no `-draft` in the file name.
- Build order after a change in a main book: `finance/en` first, because its build writes `en/pages.json`, then `finance/en-quick`, then `python3 finance/pages.py finance/en-quick` for the contents table, then `finance/en-quick` again. The same applies to Hinglish.
- Each chapter from 1 to 30 ends with `!mistake` and `!point` lines, and Chapters 2 to 27 also have `!together` lines (combined results). In the quick notes `%guide ch=N` prints everything of a chapter in one fixed order, so nothing is typed twice. This needs the course kit with `%guide` (pull request 63).
- Hinglish practice words were put in with `kit/translate.py` (todo, apply, check), so the English sheet stays the master.
- A table header mark such as `{16/70}` gives the column width and the height of empty rows.
- Finished PDFs: `/mnt/project-files/astro-course/finance-course/`.
- Dates are worked out for 22 December 2026. The votes, sub-periods and transits in the text must be checked again if the tables are remade for another date.
- Verse numbers come from the engine's rule files. They were not compared with printed books.
- Condition lists: every chapter from 2 to 27 has lists of the form "if this is present, it means this", 585 lines in each language, with special combinations, points and one worked chart. Chapter 1 teaches the weighing. The chapter is the only place to change a line. The quick notes (`%guide`) and Set 12 of the practice book read the lines from the main book, so build them again after a change. The two languages have the same lines in the same order. The format is in the kit README.
- The first sentence of a meaning must be complete alone, because the short tables print only that sentence. Lines about the sub lord belong to Chapter 27, where the word is explained.
- `LEDGER.md` lists the mistakes found and the check for each.
