# Nakshatra astrology course

The 27 stars of the Moon, for students who have done the basic course. Theme `nakshatra`. Three books, each in English and Hinglish:

| Book | Folders | Pages (English, Hinglish) |
|---|---|---|
| Course, 61 chapters, two volumes, 2,626 condition lines, 135 numbered remedies, 8 complete consultations | `en/`, `hi/` | 632, 657 |
| Quick notes: every topic in short tables, the complete set of remedies, the 8 clients, then 27 cards | `en-quick/`, `hi-quick/` | 309, 322 |
| Practice sheets, 147 sheets, 3 tests, all answers, 7 blank forms | `en-practice/`, `hi-practice/` | 306, 307 |

## Which file to change
- Chapters 8 to 34 (the 27 stars), both languages: `src/stars/*.txt` and `src/facts.py`, then `python3 src/gen.py`. It also writes `stars.json` and `cards.json` (the quick cards).
- All other chapters: English in `src/general/*.txt`, then `python3 src/general.py`. The Hinglish words are kept in `hi/words.json`: run `python3 ../kit/translate.py todo en hi 0-61`, write the missing lines, and `apply` them. Run `src/gen.py` again afterwards.
- Practice book, both languages: `src/practice.py`. The drills and their answers are in `drills.js`.
- Chapters 54 to 58 (remedies and consultations): `src/clients/*.txt`, both languages in one line (`English ¦ Hinglish`), then `src/general.py`. A single line of `src/general/*.txt` can use the same form. Lists that two chapters could share are in `src/clients/lists.txt`.
- Remedies: every remedy is a `!rem` line of the kit. Each star has four (prayer, gift, service, tree), written by `src/gen.py` from `src/facts.py`, `src/star_remedies.txt` and `src/stars`. The others stand in chapters 47 and 54. The quick notes print the complete set.
- `src/weigh.js` adds the points of every consultation and writes `weigh.json` for the table `%data sum_NAME`.
- End of every chapter (combined results, common mistakes, points to remember): general chapters in `src/ends.txt`, both languages in one line. For the 27 stars the mistakes are in `src/star_mistakes.txt`, and `src/gen.py` makes the combined results and the points from the lines of the star.
- Quick notes: written by `src/guide.py` from the chapters of the course, with `%guide` of the kit. Working tables, first page and cards are in `src/quick/`. Never edit `en-quick/00.txt` or `hi-quick/00.txt`.
- `people.json` (course) and `practice/people.json` (practice book) hold made-up people. After a change run `../kit/charts.py` and `../kit/score.py` on the folder.
- `src/transits.py` works out the star dates of the slow planets, 2027 to 2029.
- `book.css` is copied into the course and practice folders by hand after a change, `book-quick.css` into the two quick folders as `book.css`.

## Build
It needs the kit with `%guide`, `!rem` and `@client` (pull request 63).

    python3 src/general.py && python3 ../kit/translate.py check en hi && python3 src/gen.py && node src/weigh.js && python3 src/practice.py

    export NODE_PATH=$(npm root -g)
    node ../kit/make.js en && node ../kit/make.js hi    # writes the page numbers
    python3 src/guide.py
    for b in en-quick hi-quick en-practice hi-practice; do node ../kit/make.js $b; done

The course comes first, because the other books point to its pages. The PDF lands in `out/`. A name ending in `-draft` means a checker found something.

`LEDGER.md` lists the mistakes that were found and what was left out on purpose.
