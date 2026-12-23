# Prashna (question chart) course
Six books, English and Hinglish: the course (44 chapters, 518 condition lines), quick guide (`en-quick`, `hi-quick`, 114 pages) and practice sheets (114 sheets, 3 tests, all answers).

Build: `./build.sh en hi en-quick hi-quick en-practice hi-practice`. Build `en` and `hi` first, because the quick guide prints their lines and page numbers (`pages.json`). The course needs the kit with `!together`, `!mistake`, `!point` and `%guide` (PR 63). The PDFs land in `out/`, as `-draft.pdf` when a check of the kit fails.

| Path | What it holds |
|---|---|
| `src/en*`, `src/hi*` | The text. Change English first. Then `../kit/translate.py todo`, `apply` and `hi_fill.py` update the Hinglish. The folders `en`, `hi` and so on are written by `gen.js`, so do not edit them. |
| `conditions.js`, `general.js`, `houses.js`, `planetsin.js`, `cites.json` | The condition lists with meanings, points and book verses, in both languages |
| `extras.txt` | Combined results, common mistakes and points to remember of Chapters 1 to 41, in both languages. `%g extra` puts them at the end of a chapter and adds up the points of each pair. The guide takes them from the finished course. |
| `ctx.js`, `judge.js`, `pick.js` | The calculation of a chart, the four tests, the weighing and the time |
| `questions.js`, `main/`, `practice/`, `kpgen.py` | The 73 made-up questions and their charts, and the number method |
| `practice-gen.js`, `quick-gen.js`, `says.js` | The sheets with their answers, the titles of the guide, the lines for the client |
| `check.py` | A second, separate calculation of every chart and answer. Needs swisseph. Run it after any change to a chart or a rule. |

The points of a condition (1 to 4) and the weighing sheet are a modern working method, not from an old book.
