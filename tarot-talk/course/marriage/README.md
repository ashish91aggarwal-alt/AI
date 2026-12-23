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
- Words of the Hinglish course are in `hi/words.json`. After a change in `en/` use `translate.py todo en hi 0-31` and `apply`.
- Sheets 88 to 116 of the practice book print the facts that a chart picture does not show with `%drill facts` (Moon, combust, retrograde, strength, dasha, D9).

## Guide (quick notes), fourth edition
- Every chapter ends with `!together` (combined results), `!mistake` and `!point` lines. The quick notes print each topic with `%guide ch=N`: conditions, special combinations, combined results, common mistakes, points to remember. Change them only in `en/` and `hi/`.
- Needs the kit of PR 63 (`birthL7`, `!together`, `%guide`).
- Order of a build: `en` and `hi` (they write `pages.json`), then the quick notes, then `quick-pages.py`, then the quick notes again, because their list of topics (page 18) takes its numbers from the built PDF.
