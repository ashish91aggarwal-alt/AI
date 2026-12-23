# Finance astrology course
Independent course for students who finished the basic course. Theme "finance", 35 chapters in 6 levels, with quick notes and a practice sheet book.

| Folder | Book | Pages |
| --- | --- | --- |
| `en/`, `hi/` | Main course, English and Hinglish | 223, 233 |
| `en-quick/`, `hi-quick/` | Quick notes | 18, 19 |
| `en-practice/`, `hi-practice/` | Practice sheet book: 106 sheets in 14 sets, three tests, full answers, 7 blank forms | 223, 225 |

- Both languages of a book use the same charts, the same facts and the same sheet numbers.
- `more.py` makes the money facts (periods, transits, points, D4, house groups) for the made-up people. Results are in `en/`. The practice people are in `practice/`, and none of them appears in the main course.
- `facts.js` turns the facts into tables. `words-en.js` and `words-hi.js` hold every table word. `drills.js` makes the practice sheets together with their answers, so an answer never has to be typed twice. `quick.js` makes the quick note tables.
- Build: `cd ..; export NODE_PATH=$(npm root -g); node kit/make.js finance/<folder>`. PDFs go to `out/`, which is not committed. A clean build has no `-draft` in the file name.
- After a change in a main book, refresh the page numbers in its quick notes: `node kit/make.js finance/hi | python3 finance/pages.py finance/hi`, then build `finance/hi-quick`. The same applies to English.
- Hinglish practice words were put in with `kit/translate.py` (todo, apply, check), so the English sheet stays the master.
- A table header mark such as `{16/70}` gives the column width and the height of empty rows.
- Finished PDFs: `/mnt/project-files/astro-course/finance-course/`.
- Dates are worked out for 22 December 2026. The votes, sub-periods and transits in the text must be checked again if the tables are remade for another date.
- Verse numbers come from the engine's rule files. They were not compared with printed books.
- `LEDGER.md` lists the mistakes found and the check for each.
