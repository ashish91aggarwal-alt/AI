# Finance astrology course
Independent course for students who finished the basic course. Theme "finance", 35 chapters in 6 levels.

- `en/` is the English edition (219 pages) and `hi/` is the Hinglish edition (227 pages). Same chapters, same charts, same facts.
- `more.py` makes the money facts (periods, transits, points, D4, house groups) for the made-up people. Results are in `en/`.
- `facts.js` turns them into tables. `words-en.js` and `words-hi.js` hold every table word. `hi/facts.js` only picks the Hinglish words.
- Build: `cd ..; export NODE_PATH=$(npm root -g); node kit/make.js finance/en; node kit/make.js finance/hi`. PDFs go to `out/`, which is not committed.
- Finished PDFs: `/mnt/project-files/astro-course/finance-course/`.
- Dates are worked out for 22 December 2026. The votes, sub-periods and transits in the text must be checked again if the tables are remade for another date.
- Verse numbers come from the engine's rule files. They were not compared with printed books.
- `LEDGER.md` lists the mistakes found and the check for each.
