# Vastu astrology course (complete, 33 chapters)

- `en/` and `hi/` hold the chapters. Edit these files, then build.
- Build: `cd ../kit; NODE_PATH=$(npm root -g) node make.js ../vastu/en 0-33 vastu-astrology-course-en` (use `hi` for Hinglish). A PDF without `-draft` in its name means that the checker is clean.
- `draw.js` draws the plans, grids and zones. `d4.py` works out the D4 charts. `facts.js` holds tables that are used on more than one page.
- `hinglish.py` was used once to join the line-by-line Hinglish draft with the English file.
- `LEDGER.md` lists the mistakes that were found and fixed.
