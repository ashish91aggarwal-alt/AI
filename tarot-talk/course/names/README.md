# Name and number astrology course (40 chapters, course 20 of the series)

- `en/` and `hi/` hold the main course, `en-quick/` and `hi-quick/` the quick notes, `en-practice/` and `hi-practice/` the practice book.
- Build: `KIT=<newest course kit> ./build.sh en`, then `en-quick`, then `en-practice` (the same with `hi`). The quick notes take their lists and page numbers from the main course, so always build the main course first. A PDF without `-draft` in its name means that the checker is clean. PDFs land in `out/` (not in git).
- The kit must be at least the version of pull request 63.
- Chapters 4 and 7 come from `src/numbers.js` and `src/compounds.js`; change those files and not the chapters.
- `facts.lib.js` holds the tables (letters, friends of numbers, star sounds, letter groups) in both languages, and `drills.lib.js` calculates every sheet and every answer. Nobody types an answer by hand.
- Hinglish is made from the English lines with the kit's `translate.py` (`words.json` in the `hi` folders). Change the English line first.
- `practice/` holds the made-up people and their charts (`charts.py`, `score.py` of the kit).
- `python3 src/check_sums.py out/<book>.html` recalculates names, dates, plates, phones, stars and letter counts with its own tables. It prints a few harmless lines where a row shows two names or three steps.
- `LEDGER.md` lists the mistakes that were found and fixed.

## Remedies and clients

- Chapter 34 holds the complete, numbered set of 38 remedies (`!rem` lines). Other places only point to a number with `{r:name}`. Add no remedy outside this chapter. The quick guide prints the set by itself.
- Chapters 37 and 38 hold eight complete consultations. The people are in `people.json`; after a change run `kit/charts.py` and `kit/score.py`, then read the dasha and gochar sentences again, because only the tables change by themselves.
- These parts need the kit with `clients.js` and `transits.json`.
