# Astro-Tarot course
Three books in two languages: course (`en`, `hi`), quick notes (`en-quick`, `hi-quick`) and practice sheets (`en-practice`, `hi-practice`).

- Build one book: `sh build.sh en` (needs `NODE_PATH`, set in the script). PDFs go to `out/`, which git ignores. A name that ends in `-draft` means that the checker found something.
- Pages are written by hand in `src/<book>/NN.txt`. `gen.js` copies them to `<book>/NN.txt` and replaces the lines `%%gen ...` by condition lists and worked weighings. Never edit `<book>/NN.txt`.
- `cards.js`: links between cards and planets, signs, degrees (Golden Dawn, Book T). `data/`: meanings of the cards. `lib.js`: tables and weighing. `art.js`: our own card pictures. `parts.js`: page parts. `drills.js`: practice sheets with calculated answers.
- `people.json` holds the people of the course, `practice/people.json` those of the practice book. Run the kit's `charts.py` and `score.py` after a change.
- Hinglish: `hi.js`, `data/*.hi.txt` and `src/hi*`, made line by line from English with `../kit/translate.py`. Change English first.
