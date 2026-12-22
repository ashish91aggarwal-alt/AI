# Mistake ledger, Level 3 course (English edition)
Mistakes found while the book was written and read, and what was done.

| Where | What was wrong | Fix |
|---|---|---|
| Chapter 39, charts 2 to 4 | Strong and weaker Krishnamurti houses did not follow the definition in Chapter 11 | Taken again from the tables |
| Chapter 35 | Rounding put the Sun in Pisces at the moment it enters Aries | The chart is made one minute later |
| Chapter 36 | Two nakshatras of Rohan's count were left as unfinished text | Written as Dhanishta, Rohini and Ashlesha |
| Chapter 37 | The work example said that all schools describe the same kind of work, which the charts do not show | The Krishnamurti result (sub lord Ketu) is written out and the claim removed |
| Chapter 40 | Argala answer left out house 5, which Chapter 5 teaches | House 5 added |
| Chapter 40 | Remedy length was 43 days, while Chapter 21 teaches 40 to 43 days | Same length in both |
| Chapters 33 and 42 | Jaimini Upadesha Sutras was also spelled Upadesa | One spelling |
| Chapters 25, 28, 39, 40 | Directions written with small and capital letters | Capitals everywhere |
| Chapters 34, 35, 37, 42 | Table cells that were not full sentences | Rewritten |
| Chapters 31, 33 | Notes and second paragraphs printed outside their boxes | Moved inside |
| Chapters 10, 12, 39, 40 | Questions and answers fell on different pages | Page breaks moved |
| Safety page of the ready reference | Helpline numbers mixed into another table | Own heading |

## How it was checked
- The checker of the course kit gives no messages.
- Every page was looked at as a small picture. Pages were not all looked at in full size.
- The text of Chapters 1 to 40 was read through once against the worked examples. Chapter 41 is copied from the chapters by a program.
- Verse and page numbers come from the engine's rule files. They were not compared again with the printed books.

## Known difference from the engine
`engine/jaimini.py` finds the direction of the chara dasha from the rising sign. This course uses the ninth sign, as in Brihat Parashara Hora Shastra 46.167. The engine was not changed.

## Hinglish edition

Mistakes found and corrected:
- Planet names inside 14 chapters' charts and in the 35 year bar (Chapter 20) were still in English while the text used Surya, Chandra and Mangal. All are now the same.
- "Kaunsa" was changed to "kaun sa", and "mazboot" to "strong", so that one word has one spelling.
- Two table cells in Chapter 25 were not full sentences and were shortened.
- One line said "Book ka matlab", which makes the book speak. It now says "Touch ka matlab".
- The practice answers of Chapter 38 were cut off from their questions. They now share one page.

- The full reading changed about twenty more lines. Eight practice answers and sentences in Chapters 3, 28, 30, 33, 34, 39 and 40 were incomplete or unclear and are now full sentences. Also, "mazbooti", "salah", "vyavhaar", "dushmani" and "hissa" became everyday words, "pooche" got one spelling, "Book ke hisaab se" was replaced by the name of the table, "dharmi chart" is now explained, and the opening of the Krishnamurti part names the same three answers as Chapter 12.

How it was checked:
- The writer read the text of all chapters once more after writing. The calculated tables were compared through the scripts.
- A script compared every number, chapter by chapter, with the English edition. The few differences are numbers written as words, or the reverse.
- A second script compared planets, signs, nakshatras, karakas and directions line by line with the English edition, for Chapters 1 to 40 and 42. No fact was different.
- All pages were looked at as small pictures, and twelve of them at reading size.
- The shared checker reports no messages for spelling, unfinished sentences or unexplained words.

What was not checked:
- No Hinglish reader other than the writer has read it yet.
