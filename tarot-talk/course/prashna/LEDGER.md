# Mistake ledger, Prashna course

| Where | What was wrong | Fix |
|---|---|---|
| Money list | "The lord of house 8 is in house 1" left out one case without saying so | The hidden exception is removed |
| General list | "A benefic is in house 1, 2 or 5" did not say that the Moon is not counted | "A benefic other than the Moon" |
| Whole course | Lines in which a book speaks | Rewritten as plain facts |
| Chapter 44 | The author of Shatpanchasika had two spellings | Prithuyasas everywhere |
| Practice sheets | The last answer table or the five lines stood alone on a page | Smaller rows |
| Hinglish course | One word had several spellings (poochh-, samay and time, ginti and count) | One spelling and one word |
| Hinglish course | The speed line of the planets was wider than the page | Saturn moved into the sentence |
| Hinglish quick notes | The page on exams and homes ran over to a second page | Four conditions for each list, in both languages |
| Hinglish practice book | "videsh", "opposite houses" and "promised" beside "foreign", "ulte houses" and "banti hai" | One name for one thing |
| Whole course and guide | Combined results, common mistakes and points to remember were missing as parts of each chapter | Added to Chapters 1 to 41 in one order, and the guide prints all of it from the course |
| Combined results | Five of the first pairs, such as Jupiter and Saturn in one house in 2026, did not occur in 1321 test charts | Changed to pairs that do occur |
| Remedies | The remedies stood in one short chapter, and the topics had none | 84 numbered remedies in 18 chapters, each with its condition, reason, time and care, and the complete set in the guide |
| Client examples | The solved questions had no birth chart, dasha, gochar or remedy | Chapter 42 teaches these parts by hand, and Chapter 43 has six complete consultations |

## How it was checked
- The checker of the course kit gives no messages for the six books.
- `check.py` calculates all 73 charts again without using the builder. Positions, rising signs, tests, sums, times and answers agree. It also reads 97 of the 178 different condition lines a second time.
- Every page of the first edition was looked at as a small picture. After the update, the English guide was looked at again this way, and samples of the other books.
- Not checked: the other 81 condition lines have only the builder's own calculation. Verse numbers come from the rule files and were not compared with printed books. Minutes on the sheets are estimates.
- Every condition, combined result, mistake and point of Chapters 1 to 41 was compared with the guide in both languages, and none is missing.
- The combined results join two lines of the lists. The meaning of a pair is modern practice and not a verse.
- The dashas, the gochar and the points of the six consultations were worked out a second time by `check.py`, with no difference. The clients are made up. The points of the birth layer are modern practice.
