# Marriage astrology course
A complete topic course for students who finished the basic course. English is in `en/`, Hinglish in `hi/`.
- `data/`: made-up people and every calculated number. Rebuild with `PY=<python with pyswisseph> data/run.sh`.
- `en/facts.js`: tables printed with `%data` (marriage card, Navamsha, dasha links, windows). `hi/` uses the same file.
- Build: `cd ../kit && NODE_PATH=$(npm root -g) node make.js ../marriage/en` (or `hi`). PDFs go to `out/`, which is not committed.
- All readings are for 22 December 2026. Jupiter and Saturn dates are in `data/marriage.json`.
- `practice/`: 32 other made-up people for the practice sheets, their numbers and `drills.js` (questions and answers in both languages). Rebuild with `charts.py`, `score.py` and `data/marriage.py practice`.
- `en-practice/`, `hi-practice/`: practice sheet book. `en-quick/`, `hi-quick/`: quick notes. Build them like the course.
- After the course is built again, run `quick-pages.py`, so that the quick notes point to the right pages.
- `LEDGER.md`: what the second edition added, corrected or left out.

After `translate.py apply` on the practice book, translate the `%tick` line in `hi-practice/14.txt` by hand again, because that line is copied as it is.

## Condition lists (third edition)
- Every chapter from 2 to 27 and chapter 29 has lists in the kit's shared form (`%list`, `!if`, `!combo`, points, sources). The quick notes and the practice book read them from `en/` or `hi/` through `mainBook`, so a meaning is changed only there.
- Words of the Hinglish course are in `hi/words.json`. After a change in `en/` use `translate.py todo en hi 0-35` and `apply`.
- Sheets 88 to 116 of the practice book print the facts that a chart picture does not show with `%drill facts` (Moon, combust, retrograde, strength, dasha, D9).

## Guide (quick notes), fourth edition
- Every chapter ends with `!together` (combined results), `!mistake` and `!point` lines. The quick notes print each topic with `%guide ch=N`: conditions, special combinations, combined results, common mistakes, points to remember. Change them only in `en/` and `hi/`.
- Needs the kit of PR 63 (`birthL7`, `!together`, `%guide`).
- Order of a build: `en` and `hi` (they write `pages.json`), then the quick notes, then `quick-pages.py`, then the quick notes again, because their list of topics (page 18) takes its numbers from the built PDF.

## Remedies and clients, fifth edition
- Four new chapters: 30 (choosing a remedy), 31 (one complete consultation), 32 and 33 (seven clients). The final test is now Chapter 34 and the ready reference is Chapter 35.
- Every remedy is a `!rem` line in `en/` and `hi/`, 67 in all. The guide prints the complete set with `%remedyset`. Never write a remedy anywhere else: point to it with `{r:name}`.
- 16 consultations start with `@client`. Their charts are in `data/people.json`. The kit calculates the chart, dasha, transit and weighing; the sentences around them belong to 22 December 2026 and must be checked by hand if that date changes.
- `data/marriage.py` also calculates the pratyantar dashas (`%data inner_X`).
- `quick-pages.py` also finds the pages of the complete set and of the clients. Run it on a finished PDF, because it does not read a draft.
