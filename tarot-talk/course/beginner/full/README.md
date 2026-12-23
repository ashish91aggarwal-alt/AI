# Beginner Jyotish course: full book
Built for a student who knows no astrology. Hinglish, 7 levels, 41 chapters, about 525 pages, plus a 15-page quick guide, a list of sources and a mistake ledger.

- Text: `ch/*.txt` (course), `chq/00.txt` (quick guide), `chs/00.txt` (sources, generated).
- Generated, so edit the source and rerun: `ch/38.txt` from `practice.py` + `practice.json` + `practice_intro.txt`/`practice_end.txt`; `ch/40.txt` from `ref.py` + `ref_tmpl.txt`; the `%% LT` blocks from `lagna_tables.py`; `chs/00.txt` from `sources.py`.
- Facts that appear on more than one page (names, karak, rashi, ghar, sawaal to ghar, madadgaar) live only in `master.js` and are printed with `%data NAME`. Planet strength comes from `score.py` (writes `score.json`). Never type such a table by hand.
- `style.json` holds the one spelling and one name for each thing, and the banned phrases (no "course ki salah", no "agle page", no bare verse codes). A rule from a book names the book; own advice goes in `!tip`.
- Mistake ledger: add a row to `ledger.json`, run `ledger.py` (writes `chl/00.txt`).
- Charts come from the astro engine: `charts.py` writes `charts.json` (needs pyswisseph in a venv).
- Build: `export NODE_PATH=$(npm root -g)`, then `node make.js`, `node make.js 0-99 quick chq`, `node make.js 0-99 sources chs`, `node make.js 0-99 ledger chl`. PDFs go to `../out/`.
- If a page overflows, body text is under 12 pt, an astrology word is used before it is explained (`lexicon.js`), or `style.json` is broken, the build exits with an error and writes only `NAME-draft.pdf`.
- Look at pages: `./sheet.sh course 1 60 12 28` or `./pick.sh course 4 70 28 95`.
- Dates in the timing tables are as of 22 December 2026 and need a refresh after 2029.
