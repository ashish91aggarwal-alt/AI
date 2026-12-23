# Nadi astrology course (43 chapters, course 21 of the series)

- `en/` and `hi/` hold the main course, `en-guide/` and `hi-guide/` the quick guide, `en-practice/` and `hi-practice/` the practice book.
- Build: `KIT=<newest course kit> ./build.sh en`, then `en-guide 0`, then `en-practice` (the same with `hi`). The guide takes its lists, remedies, client answers and page numbers from the main course, so always build the main course first. A PDF without `-draft` in its name means that the checker is clean. PDFs land in `out/` (not in git).
- The kit must be at least the version of pull request 63 (it has `clients.js` for the consultations and the remedy set).
- The English main course is written in `src/text/` and made into `en/` by `src/write.py`. Change `src/text/`, not `en/`.
- `lib.js` holds the Nadi rules (directions, contacts, rounds, nadiamsha), `facts.lib.js` the tables in both languages, `comps.lib.js` the Nadi chart and road drawings, and `drills.lib.js` calculates every sheet and every answer. Nobody types an answer by hand.
- Hinglish is made from the English lines with the kit's `translate.py` (`words.json` in the `hi` folders). Change the English line first.
- `people.json` and `practice/people.json` hold the made-up people. Their charts come from `charts.py` and `score.py` of the kit.
- `sky.json` holds the sign changes of Jupiter, Saturn and Rahu (`src/sky.py`).
- Checks: `node src/check_dates.js en` lists every date in the text that nothing calculates. `python3 src/check_sums.py out/<practice book>.html` recalculates the answers with its own tables (383 checks in each language).
- `LEDGER.md` lists the mistakes that were found and fixed.
