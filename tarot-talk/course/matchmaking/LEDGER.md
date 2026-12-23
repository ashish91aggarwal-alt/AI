# Ledger, match making course

## Second edition, 23 December 2026
| Where | What was added or changed |
|---|---|
| Chapter 16 (new) | Star elements, birds, star families, pada distance, pairs of stars, two stars in one sign, the report with 40 points. Later chapters moved by one number. |
| Chapter 19 | Counting all harsh planets, and which starting point of Mars is the strongest |
| Chapter 20 | Three signs of strain, each with an agreement |
| Chapter 21 | The lord of house 7 in the partner's chart |
| Chapter 22 | Three layers, Venus with Mars and with Rahu, the wider list of Moon links, one calculated link |
| Chapter 23 | Star lords, Mercury in house 12 |
| Chapter 26 | How strong the source behind each check is |
| Chapter 31 | Three transits for a wedding day, with one real date |
| Chapter 36 | Final test grew from 30 to 40 questions |
| Chapters 37 and 38 | Tables of the smaller checks, more books in the list |
| New books | Quick notes and practice sheets |

## Mistakes found and fixed
| Where | What was wrong | Fix |
|---|---|---|
| Chapter 13 | The friendship list makes Jupiter and Saturn look like friends, but Kalaprakasika calls Jupiter hostile to Saturn | One sentence added after the list, and in the quick notes |
| Practice sheet, several proposals | Two pairs with Low support were ranked by the number of votes | Ranked by the level of support |
| Hinglish, all chapters | Words outside the shared list (sawaal, jawab, aadat, bharosa) | question, answer, habit, trust |
| Hinglish Rajju table | "Pair" for feet could be read as "pair" | Feet and Navel |
| Hinglish answers | Some headings had stayed in English | Taken from one list; a missing one now stops the build |

## Third round: conditions, meanings and weights (23 December 2026)
| Where | What was found | What was done |
|---|---|---|
| Chapters 1 to 31 | Meanings stood in running text, so a student could not look up "this is present, what does it mean" | 424 lines with condition, meaning, source and weight |
| House 2 and Mars | One book counts house 2 and another does not | Counted with the smallest weight, and the difference is named |
| Weighing | One planet that supports and presses at the same time was counted twice | Only the difference stays (Brihat Jataka 8.23); two planets do not cancel each other |
| Special combinations | Some have no verse of their own | The source names the book of the parts, or says "Modern practice" |
| Readings of couples | Row numbers were first taken in the order of the call and not of the book | `pairs.js` now follows the order of the book |
| Quick notes, first table | Page numbers were typed by hand and were one page off after the table grew | Written by `pages.js` |

## Fourth round: the quick notes hold everything of the course (23 December 2026)
| Where | What was found | What was done |
|---|---|---|
| Quick notes | They printed a part of the condition lines, grouped by subject, and had no combined results, mistakes or points to remember | One section for each of the 31 topics, printed from the course with `%guide` |
| Chapters 1 to 31 | "When two facts disagree" was missing in eight chapters and stood in the middle of the others | 172 combined results at the end of the chapters |
| Chapters 1 to 31 | Only chapter 27 had a list of mistakes | 94 common mistakes and 93 points to remember |
| Chapters 1, 3, 4 and 27 | They had no special combinations | Two in each, so there are now 432 lines |
| Chapters 1, 2, 27 and 28 | Some meanings were too short to stand alone in the quick notes, such as "Nobody is." | The first sentence now says everything |
| Chapter 17 | The quick notes printed "Moon1" for house 1 from the Moon | The place is written out |
| Six chapters | A line pointed to "a later page" when it was printed in the quick notes | The chapter is named |

## Fifth round, 23 December 2026: remedies and client consultations
| Where | What was found | What was done |
|---|---|---|
| Chapter 29 | Remedies were spread over a table and a few tips, with no limit | One fixed set of 25 with numbers, reason, length and caution; both guides print it |
| Chapter 25 | It compared years only; the mahadasha with its antardasha and the transits were missing | 22 new condition lines with sources, so there are now 454 |
| Chapter 32 | The complete match had no chart making, transits, questions or remedies | It is now a complete consultation |
| Course | No clients with a question from daily life | Eight client visits in the new chapters 35 and 36; the old chapters 35 to 38 are now 37 to 40 |
| First draft of chapters 32, 35 and 36 | The D9 rising signs were named wrongly, and Shalini received more agreements than the course allows | Corrected from the calculated charts; the limit is two agreements for a couple and one planet habit for each person |
| `match.py` | Transit dates were one day late | Dates are taken by the Indian day, the same as in the course kit |

## How it was checked
- The checkers of the course kit give no messages for any of the six books.
- The condition lines have the same sources, weights and couple readings in both languages. The drills are compared with the worked-out matches of all 44 practice pairs each time the book is built.
- Second edition: every page was looked at as a picture. Third round: every page of the two courses, the Hinglish practice book and the quick notes, and the new sheets of the English practice book.
- Fourth round: every page of both quick notes and every changed chapter end in both courses were looked at as pictures.
- Fifth round: the new and changed chapters and the new guide pages were looked at as pictures in both languages. The signs, houses, dates and strengths in the texts were compared with the calculated tables.
