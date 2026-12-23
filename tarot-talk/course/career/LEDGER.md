# Ledger of the career course
Every fact that was changed or decided, so that the same mistake does not come back.

## Changed facts
| Place | Before | Now | Why |
| --- | --- | --- | --- |
| Chapter 28, lord of the year | Strength was read from the engine output. | `facts.py` counts the five strengths by the method printed in the chapter. | The engine (`rare_more.tajika_balas`) counts from the start of the sign, so the lord of the year can come out wrong. For Meera in 2027 the Moon became the Sun. |
| Chapter 13, practice of Imran, step 5 | No link of house 3 gave no vote. | No link gives a vote for a job. | The rule table in Chapter 38 says so. The final answer stays the same. |
| Chapters 30 and later | Older numbers | One chapter was added, so all chapter names and links were renumbered. | The book has 38 chapters. |
| Book list and Chapter 13 | Career Astrology, by Rahul Kaushik | KP Astrology: The Hidden Secrets, by Rahul Kaushik | The title page of the book has this name. |
| Chapters 7 and 8 | Tables of planets and lords in houses | Condition lists with points and sources | One format for all courses. |
| Chapters 1 to 34 | Tables with the title "When lines disagree" | Combined results, common mistakes and points to remember at the end of the chapter | One order in the main book and the guide. |
| Dates of Saturn and Jupiter changing sign (Chapters 24, 31, 36, practice book) | One day late, for example 26 January 2027. | The day on which the change happens in India, 25 January 2027. | `facts.py` looked at midnight of the next day. |
| Consultation of Vikas | The Antardasha of Mars began on 19 December 2027. | 18 December 2027 | The printed dasha table shows this day. |
| Chapters 5, 10, 16, 17, 21, 22, 23, 25, 29 and 30 | Special combinations stood among the single conditions, or were missing. | Each has its own list of special combinations. Six new lines have a source. | The guide shows special combinations for the topics that have them. |
| Chapter 16, example of the weighing | The example named growing income. | It names decisions for others. | The lines of the example changed. |
| Quick guide | It showed only the lines with the most points. | It prints every line of Chapters 1 to 34. | The guide and the main book must not differ. |

## Decisions
- Points of the condition lists: 3 for the lord of the house, 2 for a planet in the house or a pair, 1 for a hint, 4 for a special combination. The points are a teaching aid from modern practice. Only the rule that the difference of one planet stays comes from a book (Brihat Jataka 8.23).
- In Chapter 13 a plus means own work and a minus means a salary. A minus there is a direction and not a fault.
- A condition whose cited page did not say the same thing was given the source Modern practice.
- Ages at which a planet matures: two modern lists differ. Both are printed as modern practice with a small weight.
- Money gate: two or more weak lords make a weak gate. At most one weak lord and two or more strong lords make an open gate. Everything else is half open. This is a teaching rule.
- Marks on the evidence page are a teaching aid and do not come from an old book.
- Question charts: in the Tajika method, places 2, 6, 8 and 12 do not look at each other.
- A remedy goes to the weakest of three planets: the lord of house 10, the lord of the Mahadasha and the livelihood planet. Rahu and Ketu have no total.
- When the Mahadasha ends within three months, the remedy looks at the lord of the next one.
- The remedies of the course are a closed set of 42: a practice, a gift and a work habit for each planet, and 15 tasks for situations. One client gets one planet and at most three remedies.

## Checks
- `rules.py` counts the votes, signs, evidence marks and windows for every person. It gives the same results as the worked examples of the main book.
- The practice book uses its own 24 made up people. The build stops when a chart of the main book is used again.
