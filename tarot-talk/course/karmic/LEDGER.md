# Karmic Astrology course: how it was made and what was corrected

| Where | Type | Before | After |
|---|---|---|---|
| 32 | Meaning of a condition | The D9 conditions could be read as the birth chart's lords | They test the lord of the house inside the D9 chart itself, and the text says so |
| 35 | Count | Lal Kitab debts looked rare and heavy | The share is counted: 91 of 100 charts show at least one, so it is no reason for fear |
| 49 | Count | "Rare" and "common" without a number | Shares from 3,000 calculated charts |
| Practice, set 2 | Wording | Two sides of the axis as half sentences | Short word pairs, the same in both languages |
| Practice, set 10 | Layout | Writing lines ran over to the next page | Chart size 240, four lines on the last sheet |
| 17, 22, 26 (Hinglish) | Pure Hindi | udhaar, kaaran | copy, wajah |
| Practice (Hinglish) | Names of planets | Moon, Saturn | Chandra, Shani, as in the course |

Limits kept on purpose: nobody can prove a past life; no illness, death, guilt or curse is named; no costly remedy. Lines from today's teachers and not from an old text are marked "Modern practice".

Build: in `../kit`, `node make.js ../karmic/<folder>` for en, hi, en-quick, hi-quick, en-practice, hi-practice. After a new main build run `python3 ../jaimini/data/pages.py <build log> <lang>-quick/00.txt`, so the quick notes show the right pages.
