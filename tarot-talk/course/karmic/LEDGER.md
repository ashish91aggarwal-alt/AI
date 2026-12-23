# Karmic Astrology course: how it was made and what was corrected

| Where | Type | Before | After |
|---|---|---|---|
| Practice, set 2 | Wording | Two sides of the axis as half sentences | Short word pairs, the same in both languages |
| Practice, set 10 | Layout | Writing lines ran over to the next page | Chart size 240, four lines on the last sheet |
| 17, 22, 26 (Hinglish) | Pure Hindi | udhaar, kaaran | copy, wajah |
| Practice (Hinglish) | Names of planets | Moon, Saturn | Chandra, Shani, as in the course |
| All chapters | Missing parts | No combined results, common mistakes or points to remember; some topics had no special combinations | Every topic chapter (1 to 42 and 46) has mistakes and points, every chapter with lists has combined results, and 53 combinations were added (1,063 lines in all) |
| Quick notes | Missing parts | Only the strongest lines, 19 pages | Every topic in full through `%guide`, 142 / 147 pages |
| 41, 3, 12, 36 | Missing parts | Practices stood in several lists and tables without a border | One fixed set of 78 numbered remedies (`!rem`), printed whole in the quick notes (`%remedyset`); every reading names its remedy by number |
| 39 | Missing parts | Only the returns | Gochar of Saturn, Jupiter, Rahu and Ketu through all houses, with dasha combinations |
| 47 to 52 | Missing parts | No complete consultation | Tanvi's chart made by hand, then nine complete consultations (`@client`) |

Notes on meaning: the D9 lines for the lords of houses 1 and 9 (Chapter 32) test the lord of the house inside the D9 chart itself. The shares of how common a condition is come from 3,000 calculated charts; a Lal Kitab debt appears in 91 of 100, so the text calls it normal.

Limits kept on purpose: nobody can prove a past life; no illness, death, guilt or curse is named; no costly remedy. Lines from today's teachers and not from an old text are marked "Modern practice".

Build: in `../kit`, `node make.js ../karmic/<folder>` for en, hi, en-quick, hi-quick, en-practice, hi-practice. The kit of PR 63 is needed (`!together`, `!mistake`, `!point`, `%guide`, and `clients.js` with `!rem`, `@client`, `%remedyset`, `%clientguide`). Build the main book first, because it writes `pages.json`. After a new main build run `python3 ../jaimini/data/pages.py <build log> <lang>-quick/00.txt`, so the quick notes show the right pages.

The gochar tables of Chapter 47 and the gochar lines of the readings come from `data/gochar.json`, which `data/gochar.py` calculates for the date `today` in `book.json` (23 December 2026). Run it again when that date changes.
