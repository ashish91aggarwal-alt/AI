# Ledger of the career course
Every fact that was changed or decided, so that the same mistake does not come back.

## Changed facts
| Place | Before | Now | Why |
| --- | --- | --- | --- |
| Chapter 28, lord of the year | Strength was read from the engine output. | `facts.py` counts the five strengths by the method printed in the chapter. | The engine (`rare_more.tajika_balas`) counts from the start of the sign, so the lord of the year can come out wrong. For Meera in 2027 the Moon became the Sun. |
| Chapter 13, practice of Imran, step 5 | No link of house 3 gave no vote. | No link gives a vote for a job. | The rule table in Chapter 37 says so. The final answer stays the same. |
| Chapters 30 and later | Older numbers | One chapter was added, so all chapter names and links were renumbered. | The book has 38 chapters. |

## Decisions
- Ages at which a planet matures: two modern lists differ. Both are printed as modern practice with a small weight.
- Money gate: two or more weak lords make a weak gate. At most one weak lord and two or more strong lords make an open gate. Everything else is half open. This is a teaching rule.
- Marks on the evidence page are a teaching aid and do not come from an old book.
- Question charts: in the Tajika method, places 2, 6, 8 and 12 do not look at each other.
- A remedy goes to the weakest of three planets: the lord of house 10, the lord of the Mahadasha and the livelihood planet. Rahu and Ketu have no total.

## Checks
- `rules.py` counts the votes, signs, evidence marks and windows for every person. It gives the same results as the worked examples of the main book.
- The practice book uses its own 24 made up people. The build stops when a chart of the main book is used again.
