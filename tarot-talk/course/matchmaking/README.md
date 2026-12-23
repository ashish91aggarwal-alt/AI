# Match making astrology course

Two charts compared, for students who have done the basic course. Theme `matchmaking`. Three books, each in English and Hinglish:

| Book | Folders | Pages (English, Hinglish) |
|---|---|---|
| Course, 38 chapters in 7 parts | `en/`, `hi/` | 345, 353 |
| Quick notes | `en-quick/`, `hi-quick/` | 102, 103 |
| Practice sheets, 24 sets, 142 sheets, all answers | `en-practice/`, `hi-practice/` | 327, 332 |

## Conditions and weighing
Chapters 1 to 31 hold 432 lines of the form "if this is present, it means this", in 68 lists, with the source and a weight of 1 to 5 on each line (marks: see "Condition lists" in the kit's README). Chapters 5 to 31 also have special combinations, a table "When two facts disagree" and examples weighed for the couples; chapter 4 teaches the method and chapters 32 to 35 use it on complete matches.

- `pairs.js` works out which lines are true for each couple and writes the row numbers into the `%reading couple=…` lines: `node pairs.js en`, `node pairs.js hi`. Run it after a line is added, moved or removed. The tests are listed by list name and line order, which must be the same in both languages.
- Every chapter from 1 to 31 ends with combined results (`!together`), common mistakes (`!mistake`) and points to remember (`!point`).
- The quick notes have one section for every one of these chapters. `%guide ch=N` prints all of it from the course, always in the same order: conditions, special combinations, combined results, common mistakes, points to remember. This needs the course kit with `%guide` (pull request 63), and the practice book asks about them, so a meaning is written once, in the course.

## Files
- `people.json`, `couples.json`: the made-up people and couples of the course. `match.py` works out `match.json`; `facts.js` turns it into every printed table in both languages, so a number is never typed twice. `node dump.js table_name` prints a table.
- `practice/`: the 40 people, 20 couples and 24 proposal pairs of the practice book, in the same format. After a change: `../kit/charts.py practice`, `../kit/score.py practice`, `match.py practice` (needs pyswisseph and numpy).
- `drills.js`: the drills of the practice book in both languages. Small drills make questions from a seed; the rest print the tables of `facts.js`. When it loads it compares its own rules with `match.json` and stops if they differ.
- `pages.js`: saves the chapter pages of the course and the section pages of the quick notes in `pages.json`, for the first tables of the quick notes.
- `LEDGER.md`: what changed and which mistakes were found.

## Build
From this folder, course first, because the quick notes point to its pages:

    export NODE_PATH=$(npm root -g)
    node ../kit/make.js en | node pages.js en
    node ../kit/make.js hi | node pages.js hi
    for b in en-quick hi-quick; do node ../kit/make.js $b | node pages.js $b; done   # twice if a section moved
    for b in en-practice hi-practice; do node ../kit/make.js $b; done

The PDF lands in `out/`. A name ending in `-draft` means a checker found something; the message says what, and the file without `-draft` is then old.

## Hinglish quick notes and practice book
They are made line by line from the English text with `../kit/translate.py` (`todo`, `apply`, `check`); the words are kept in `words.json`. After `apply` on the practice book, chapter ranges such as "3 to 12" in the `%sheet` lines need "se":

    sed -i -E '/%sheet/s/([0-9]) to ([0-9])/\1 se \2/g' hi-practice/*.txt

The Hinglish course itself (`hi/`) is edited by hand.
