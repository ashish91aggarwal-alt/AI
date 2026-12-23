# Writing rules for every course

Ashish and Sakshi set these on 22 and 23 December 2026. The checker (`make.js`) enforces the ones marked **auto**.

## 1. What they asked for, in their words
- "The student does not know a word of astrology." Explain every term the first time it appears. Topic courses may assume the basic course is done. If they need Level 2 or Level 3 knowledge, teach it in place. **auto** (term list)
- "Use complete sentences only. No ab writing practice." Read it as both: no abbreviated writing and no AI-sounding writing. **auto** (every paragraph, list item and box, and every table cell of four or more words)
- Sakshi does not like lines such as "vigyan ganit batata hai" or "granth matlab". They sound like AI to her. Science, mathematics, books and scripture never "speak". **auto**
- Make the full English edition first. Then write the Hinglish edition.
- Hinglish means the way people really talk: science, symbol, result, strength, house, sign, remedy. Do not write pure Hindi in English letters: no vigyan, chinha, parinaam, granth, adhyay, shlok. Say "Lagna, yani rising sign" and use both. **auto** (word list)
- Each course has its own colour theme (`themes.json`).
- "Keep in the course exact inference: if this is the condition, then this is the meaning. Extensive list of condition to meaning at every place, along with special combinations and weighing." Every topic of every course ends its explanation with a condition list, a list of special combinations and one worked weighing. The format is in `README.md`, "Condition lists". The meanings come from the books, never from imagination. **auto** (source, points and wording of every condition; list of chapters without conditions)
- "There shall be set of remedies possible in the course guide so student dont go beyond that in that course." Every course has one fixed, numbered set of remedies (`README.md`, "Remedies"). **auto** (a consultation can use only this set)
- "Add multiple life-like examples. A complete example of chart making and reading, gochar reading, internal and main dasha. Then answers to client questions. Weighing and finally remedies add in all the courses." Every course has several complete consultations in the nine parts of `README.md`, "A complete consultation". **auto** (parts, order, questions, remedies)
- Topics are never skipped. Each course is complete on its own.

## 2. How to write
1. Write the way a patient teacher talks to one student. Use short sentences with ordinary words. One idea goes in one sentence.
2. Do not write slogans or clever closing lines ("Planets do not decide, people do"). Do not write "not just X but Y", "it is not X, it is Y", or a row of three matching phrases. Do not open every chapter with a metaphor. One comparison from daily life is fine when it really explains something.
3. No dashes. No short forms: write "minutes", "for example", "Chapter 5", and the full name of a book. **auto**
4. Show every skill by hand, one step at a time, with a chart for each step, and then give practice with answers. Never show only the finished chart.
5. If a number appears, show where it came from: the birth details, the app setting and the calculation.
6. If a page introduces three words, that page explains those same three words. The heading, the promise at the top and the content must match.
7. One thing has one name everywhere. Repeated facts are printed with `%data`, never typed by hand. **auto** for planets, signs, houses, questions and strength
8. The book never quotes itself ("according to this course", "our advice"). Cite only outside books, with the name of the book and the verse or page. Practical advice without a book goes in a `!tip` box. **auto**
9. Never invent a verse. If no book says it, say that plainly. Modern books are put in our own words and cited.
10. A date is written as a date, never as "now" or "today".
11. Check one and many: one sign, two signs.
12. An example must follow its own rule. Work the example from the chart data (`score.json`), not from memory. Print the chart on the page that asks about it.
13. Quiz: every question has a complete answer on the same page. Numbers run on correctly.

## 3. Safety rules
- **Health:** never name an illness, never stop a medicine, never predict death. Send the client to a doctor.
- **Children:** never predict the sex of a baby. Never promise a pregnancy.
- **Court, visa, exams:** never promise a result. Send the client to a lawyer or the right office.
- **Black magic:** never confirm that someone did it and never name a person. Calm the client, and send them to a doctor or a counsellor where needed.
- **Marriage:** never reject a match because of one dosha. Violence at home is a matter for help, not for a chart.
- **Remedies:** free or cheap, safe and useful. No gemstones to buy and no costly rituals. Never sell fear.
- Say plainly that astrology is a traditional belief system and carries no guarantee.
- Helplines used in India, checked in December 2026: 112 emergency, 14416 Tele-MANAS, 181 women, 1098 children, 15100 legal aid, 1930 online money fraud, 14567 senior citizens.

## 4. Types of mistakes to hunt for
An outside reviewer found 19 types in the first edition. Read the finished book once for each group.

| Type | Example from the first edition | Caught by |
| --- | --- | --- |
| Wrong diagram data | The rising sign was 0 | auto |
| One colour or number with two meanings | Green meant luck on one page and trade on another | auto |
| One word with two meanings | "Ghar" for house, sign and home | reading |
| One thing with two names | mitra, dost, saathi | auto |
| Two pages disagree on a fact | Two lists of supportive planets | `%data` |
| The example breaks its own rule | A weak planet called strong | `score.json` |
| A promise without content | "You will learn three things", but four others follow | reading |
| A skill used before it is taught | Planets placed in houses without showing how | reading, term list |
| The wrong label | Advice inside a "Rule" box | reading |
| A pointer to nowhere | "See the next page" | auto |
| Singular and plural | "two sign" | reading |
| Two spellings | jaate, jate | auto |
| The book quotes itself | "As per the course" | auto |
| A date that will grow old | "Saturn is in Pisces now" | reading |
| Wrong speaker or tone | Only a man's voice in sample lines | reading |
| Quiz without a full answer | A question on one page and its answer on another | reading |
| An unclear or repeated line | | reading |
| Wrong arithmetic | "Six pages a day, three months" | reading |
| An example without its chart | "Look at Dev's chart" | reading |

Keep a ledger: chapter, type, before, after. See `../beginner/full/ledger.py` for the PDF version.

## 5. Order of work
1. Make the contents list. Each chapter needs a promise, an explanation, a worked example, rules with sources, condition lists with special combinations and a worked weighing, practice with answers, and at the end combined results, common mistakes and points to remember. The quick guide prints all of it with `%guide` (README, "Quick guide").
2. Write the English chapters. Build often: `node make.js <book folder> 0-5`.
3. Clear every message from the checker. A book with any message is written only as `NAME-draft.pdf`.
4. Look at every page as a picture (`sheet.sh`). Text checks cannot see an overlap.
5. Read the whole book once as a new student and once as Sakshi: would she say this line aloud?
6. Write the Hinglish edition from the finished English edition, then repeat steps 3 to 5.
