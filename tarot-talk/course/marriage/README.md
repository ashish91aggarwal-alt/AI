# Marriage astrology course
A complete topic course for students who finished the basic course. English is in `en/`, Hinglish in `hi/`.
- `data/`: made-up people and every calculated number. Rebuild with `PY=<python with pyswisseph> data/run.sh`.
- `en/facts.js`: tables printed with `%data` (marriage card, Navamsha, dasha links, windows). `hi/` uses the same file.
- Build: `cd ../kit && NODE_PATH=$(npm root -g) node make.js ../marriage/en` (or `hi`). PDFs go to `out/`, which is not committed.
- All readings are for 22 December 2026. Jupiter and Saturn dates are in `data/marriage.json`.
