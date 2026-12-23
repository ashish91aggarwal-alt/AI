# Astro-Tarot course
Three books in two languages: course (`en`, `hi`), quick notes (`en-quick`, `hi-quick`) and practice sheets (`en-practice`, `hi-practice`).

- Build one book: `sh build.sh en` (needs `NODE_PATH`, set in the script). PDFs go to `out/`, which git ignores. A name that ends in `-draft` means that the checker found something.
- Pages are written by hand in `src/<book>/NN.txt`. `gen.js` copies them to `<book>/NN.txt` and replaces the lines `%%gen ...` by condition lists and worked weighings. Never edit `<book>/NN.txt`.
- `cards.js`: links between cards and planets, signs, degrees (Golden Dawn, Book T). `data/`: meanings of the cards. `lib.js`: tables and weighing. `art.js`: our own card pictures. `parts.js`: page parts. `drills.js`: practice sheets with calculated answers.
- `people.json` holds the people of the course, `practice/people.json` those of the practice book. Run the kit's `charts.py` and `score.py` after a change.
- Hinglish: `hi.js`, `data/*.hi.txt` and `src/hi*`, made line by line from English with `../kit/translate.py`. Change English first.
- End of every chapter: `%%gen guide N` prints the combined results, common mistakes and points to remember from `data/guide.<lang>.txt`.
- Quick notes: `%%gen topic N` and `%%gen quick N` print one chapter with the kit's `%guide` and one `%qcard` per card. Order of the build: `sh build.sh en`, `python3 pages.py en`, `sh build.sh en-quick` (the same with `hi`), because the quick notes name the pages of the course. This needs the kit of 23 Dec 2026 (PR 63) or later.
- Chapters 34 to 37 (gochar, remedies, consultations): `data/gochar.json` has the positions on the day of the consultations, `data/gochar.<lang>.txt` the meanings (`%%gen gochar Saturn`), and `data/remedy.<lang>.txt` the fixed remedy set, which `%%gen remedy Sun` and `%%gen elements` write as `!rem` lines. A remedy is never added anywhere else. The option `gochar` in `%%gen weigh` adds Saturn and Jupiter with 1 point each. The eleven clients use the kit's `@client` layout, `%remedyset` and `%clientguide`, so the kit must be the one with `clients.js`.
