# Beginner Jyotish course: full book
Built for a student who knows no astrology. Hinglish, 7 levels, 41 chapters, about 510 pages, plus a 15-page quick guide and a list of sources.

- Text: `ch/*.txt` (course), `chq/00.txt` (quick guide), `chs/00.txt` (sources, generated).
- Generated, so edit the source and rerun: `ch/38.txt` from `practice.py` + `practice.json` + `practice_intro.txt`/`practice_end.txt`; `ch/40.txt` from `ref.py` + `ref_tmpl.txt`; the `%% LT` blocks from `lagna_tables.py`; `chs/00.txt` from `sources.py`.
- Charts come from the astro engine: `charts.py` writes `charts.json` (needs pyswisseph in a venv).
- Build: `export NODE_PATH=$(npm root -g)`, then `node make.js 0-41 course ch`, `node make.js 0-0 qg chq`, `node make.js 0-0 src chs`. PDFs go to `../out/`.
- The build fails if a page overflows, body text is under 12 pt, or an astrology word is used before it is explained (`lexicon.js`).
- Look at pages: `./sheet.sh course 1 60 12 28` or `./pick.sh course 4 70 28 95`.
- Dates in the timing tables are as of 22 December 2026 and need a refresh after 2029.
