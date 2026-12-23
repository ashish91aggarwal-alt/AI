# Match making astrology course

Two charts compared, for students who have done the basic course. 37 chapters in 7 parts, theme `matchmaking`.

- `en/` and `hi/`: the text of each edition, one file per chapter. `en/facts.js` and `hi/facts.js` load the shared `facts.js`.
- `people.json`, `couples.json`: the made-up people and couples. `match.py` works out `match.json`; `facts.js` turns it into every printed table, so a number is never typed twice.
- `node dump.js table_name` prints a table for checking.

Build from this folder:

    export NODE_PATH=$(npm root -g)
    node ../kit/make.js en
    node ../kit/make.js hi

The PDF lands in `out/`. A name ending in `-draft` means a checker found something; the message says what.

Changes made to this copy of the kit: a quiz stays on the same page as its answers, a short line stays with the table after it, and `words` in `book.json` can change labels such as "Level" to "Part".
