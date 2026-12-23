# Match making astrology course

Two charts compared, for students who have done the basic course. Theme `matchmaking`. Three books, each in English and Hinglish:

| Book | Folders | Pages (English, Hinglish) |
|---|---|---|
| Course, 38 chapters in 7 parts | `en/`, `hi/` | 219, 222 |
| Quick notes | `en-quick/`, `hi-quick/` | 18, 18 |
| Practice sheets, 24 sets, 112 sheets, all answers | `en-practice/`, `hi-practice/` | 268, 271 |

## Files
- `people.json`, `couples.json`: the made-up people and couples of the course. `match.py` works out `match.json`; `facts.js` turns it into every printed table in both languages, so a number is never typed twice. `node dump.js table_name` prints a table.
- `practice/`: the 40 people, 20 couples and 24 proposal pairs of the practice book, in the same format. After a change: `../kit/charts.py practice`, `../kit/score.py practice`, `match.py practice` (needs pyswisseph and numpy).
- `drills.js`: the drills of the practice book in both languages. Small drills make questions from a seed; the rest print the tables of `facts.js`. When it loads it compares its own rules with `match.json` and stops if they differ.
- `pages.js`: saves the chapter pages of the course in `pages.json` for the first table of the quick notes.
- `LEDGER.md`: what changed and which mistakes were found.

## Build
From this folder, course first, because the quick notes point to its pages:

    export NODE_PATH=$(npm root -g)
    node ../kit/make.js en | node pages.js en
    node ../kit/make.js hi | node pages.js hi
    for b in en-quick hi-quick en-practice hi-practice; do node ../kit/make.js $b; done

The PDF lands in `out/`. A name ending in `-draft` means a checker found something; the message says what, and the file without `-draft` is then old.

## Hinglish quick notes and practice book
They are made line by line from the English text with `../kit/translate.py` (`todo`, `apply`, `check`); the words are kept in `words.json`. After `apply` on the practice book, chapter ranges such as "3 to 12" in the `%sheet` lines need "se":

    sed -i -E '/%sheet/s/([0-9]) to ([0-9])/\1 se \2/g' hi-practice/*.txt

The Hinglish course itself (`hi/`) is edited by hand.
