# Course kit: builds every Tarot Talk By Sakshi course as an A4 PDF
**This is the one kit for every course (joined on 23 December 2026). The copy in the shared project folder and the copy in the repository are the same. If you need a new part, add it here and in the shared copy, and do not keep a second version.**

Read `RULES.md` before writing a word.

## Start a new course
1. Copy `example/` to `../<course>/en/`. In `book.json` set `title`, `subtitle`, `blurb`, `lang` (`en` or `hi`), `theme` (a name from `themes.json`), `levels` (names of the parts; the first is the front part) and `file` (name of the PDF).
2. For a course that follows the basic course, set `"knowsBasic": true` and list its own new words in `lexicon.json`, for example `[["pada lagna","pada lagnas?"]]`. The checker then wants each word explained with `[[word|meaning]]` before it is used.
3. Charts: put `charts.json` in the course folder and point `"charts"` to that folder. `../basic/charts.json` holds the 20 made-up people of the basic course (Rohan, Meera, Kabir and others). New people: `charts.py`. Then run `python3 score.py <folder>`.
4. Own tables: `facts.js` next to the pages, `module.exports=M=>({name:()=>["| A | B |","| 1 | 2 |"]})`, printed with `%data name`.
   Own page parts: `comps.js` next to the pages, `module.exports=(K,M,W)=>({name:(text,format)=>html})`, used as `%name text`. Own styles: `book.css` next to the pages.
5. Build: `export NODE_PATH=$(npm root -g); node make.js ../<course>/en` (whole book) or `... 3-4 part` (chapters 3 and 4 as `part.pdf`). The PDF goes to `../<course>/out/`.
6. Look: `./sheet.sh book.pdf look.png 7 40 1-35`.

## Page language (one line is one part)
| Line | What it makes |
| --- | --- |
| `@level 1 \| Name \| One sentence. \| do this; do that` | full colour page for a part |
| `@ch 5 \| Title \| Opening line.` | chapter banner on a new page |
| `@sec Title` | page heading without a chapter number |
| `@can do this; do that` | "After this chapter you will be able to" |
| `>> text` | larger opening paragraph |
| `## `, `### ` | headings |
| `- `, `1. ` | lists |
| `[[term\|meaning]]` | bold term with its meaning, also sent to the glossary |
| `**bold**`, `{p5}` | bold, and a live link to the page where Chapter 5 starts |
| `!rule Book 1.2 :: text ~~ when it is weaker` | rule box with its source. Also `~+` better, `~!` please note, `~n` note |
| `!tip`, `!example`, `!caution`, `!remember`, `!picture`, `!remedy` | other boxes. `//` starts a new paragraph |
| `^ Brihat Jataka 1.6` | small source line |
| `\| a \| b \|` | table, the first row is the heading |
| `%data planets` | table from the master list: planets, planets_full, exalt, signs, houses, strength, questions, questions_full, karaka, rising1 to rising12, rising_all, star, lord_1 to lord_12 (the lord of that house for every rising sign), score_NAME, report_NAME, houses_NAME |
| `%kundli s=280 chart=rohan hl=4b,7b \|\| text // text` | chart from birth details with text beside it |
| `%kundli s=280 lagna=3 t=6:Sun;4:Moon,Rahu` | chart typed by hand. `houses` numbers the boxes 1 to 12 |
| `%aspect Saturn 3,7,10 \|\| text` | arrows from a planet |
| `%cards 3 \|\| {g}Title :: text \|\| ...` | cards. Colours g, b, r, y, p, n |
| `%steps A :: text \|\| B :: text` | numbered steps |
| `%vs Do :: a.; b. \|\| Do not :: c.; d.` | two columns, green and red. `{n}` before a title makes it neutral |
| `%flow A::text > B::text` | arrows in a row |
| `%facts Lord: Mars; Element: Fire` | fact strip |
| `%planet Sun \| title \| small line`, `%sign 1 \| small line`, `%house 1 \| title \| small line` | big page headers |
| `%dasha Ketu:7;Venus:20`, `%scale`, `%zodiac`, `%orbs`, `%sky`, `%horizon`, `%phases`, `%halves`, `%body`, `%naks a,b,...` | drawings |
| `%blank 4`, `%emptychart` | lines to write on, an empty chart |
| `?? question :: answer`, `%quizfrom 11` | quiz with its answers under it |
| `===`, `====` | new page if the page is two thirds full, new page always |
| `%toc`, `%glossary` | contents and glossary |

House colours are fixed: 1, 5, 9 green; 4, 7, 10 blue; 6, 8, 12 red; 2, 3, 11 yellow. `p` (purple) and `n` (light brown) are free for anything else.

A table whose first column holds only numbers gets a narrow first column, and a table with long first cells and short values gets a wide one. This happens by itself. Use `====` before answers that must start on their own page.

## A course in two volumes
Write `@volume 1 | Subtitle | One sentence for the cover.` as the first line of the first file, and `@volume 2 | ...` as the first line of the file where the second volume starts. The build then writes `NAME-volume-1.pdf` and `NAME-volume-2.pdf`. Each volume has its own cover and its own page numbers, and `%toc` lists only the chapters of its own volume, so put `@sec Contents` and `%toc` in both. A page number that points to the other volume is printed as "page 45 of Volume 1" without a link. `%glossary` at the end of Volume 1 prints the words up to that place, and at the end of Volume 2 it prints all words. Messages of the checker show the page as `2-45`. See `../basic/en/00.txt`, the end of `22.txt` and the start of `23.txt`.

## Practice sheet book
Every course has one book of practice sheets with full answers. `example-practice/` shows every drill, `../basic/en-practice/` is a whole book, and `../basic/practice/` holds its 45 new made-up people: three for each rising sign, six for charts by hand and three for the tests.

In `book.json` set `"practice": true`, `"words": {"chapter": "Set", "level": "Part"}` and `"mainCharts": "../charts.json"` (the build stops if a practice chart is already used in the main book). Point `"charts"` to a folder of your own, with its own `people.json`, then run `charts.py` and `score.py` there. To use the 36 people of the basic course again in another course, give them new birth details: a student has already seen their answers.

| Line | What it makes |
| --- | --- |
| `%sheet easy \| 3, 7 \| 10 \| Count the houses` | a new numbered sheet on a new page: level (easy, medium, hard), chapters to learn first, minutes, title |
| `%sheet form \| \| \| Chart form` | a blank form, which needs no answer |
| `@@ any page line` | belongs to the answer of this sheet |
| `%drill name key=value` | questions and their answers, made from the chart data |
| `%sheets` | table of the sheets of this set, with links |
| `%answers` | all answers that were not printed yet, each with a link back to its sheet |
| `{s12}`, `{a12}` | page of sheet 12, page of its answer |
| `%kundli s=300 num1=4` | chart with only the number of house 1, and with some planets if you add `t=3:Mars;5:Moon`. `%emptychart` has no number |
| `%kundli chart=rohan zoom=D9` | the divisional chart (D7, D9 or D10) of a person |
| `%grid 2 s=300 num1=1 :: A. Write the lords. \|\| s=300 num1=2 :: B. Write the signs.` | charts side by side |
| `\| Planet{16} \| My line \|` | column width in percent, for columns to write in. `{16/70}` also makes every row with an empty cell 70 pixels high |
| `%marks`, `%tick` | box for points, boxes to tick |

Drills for every course: `count`, `signs`, `lords`, `dignity`, `combust`, `aspects`, `together`, `western`, `nakshatra`, `navamsha`, `firstdasha`, `antardasha`, `transit`, `relatives`, `signfacts`, `roles`, `naknumber`, `goodtransit`, `mangal`, `cancel` (four ways of cancelled debilitation), `lordcharts` (small charts with three planets) (each with `n=` questions and `seed=`, another seed gives other questions), and for one person: `risingchart r=3 chart=divya`, `place chart=`, `about chart=` (chart, birth details and running dasha), `score chart=`, `lordwork chart= houses=2,7,10`, `whosees chart= houses=`, `patterns chart=`, `degrees chart=`, `skychart chart=`, `moonwork chart=` and `d9chart chart=` (one birth chart by hand in three sheets), `seven chart= house=10 ruler=Saturn,Sun zoom=D10` (the seven steps with three votes; with `blind=1` the student chooses the house and the zoom chart). Other drills go in `drills.js` in your book folder, in the same form: `module.exports=(M,{lang,charts,score,today})=>({name:({n,seed})=>({q:[page lines],a:[page lines]})})`.

In `book.json`, `"freeColours": [1, 2]` lists the sets that show supportive and testing lords in green and red (drill `risingchart`), so that the check of the house colours leaves them alone.

A sheet without an answer stops the build. Rules for the questions: made-up people only, no chart from the main book, no topic before its chapter, and no question about death, the result of an illness or the sex of a child.

`%data empty_1` to `empty_12` prints what each planet does as a lord for that rising sign before any planet is placed, and `%data empty_signs_1` to `empty_signs_12` prints what the sign alone says about money, partner and work.

`translate.py` keeps the marks, drills and answers of a practice book, so only the words need work.

## Other tools
- `reference.js`: the ready reference tables (dasha pages, nakshatras, transit dates, quick lists), printed with `%data`.
- `python3 sources.py <book folder> <source list folder>`: writes the list of outside books and the verses that the pages use. A Hinglish source list needs its fixed sentences in `text.json` (see `basic/hi-sources/text.json`).
- Second language: `cd ../basic; python3 ../kit/translate.py todo en hi 0-41` prints every line that still needs words, as `chapter.line text`. Put the new lines in a file in the same form and run `python3 ../kit/translate.py apply en hi lines.txt`. Marks, charts, numbers and tables are copied by the program, the words are kept in `hi/words.json`, and a missing line or a changed number is reported.
- `style-en.json`, `style-hi.json`: `spelling` (word that is not allowed, and the word to use), `titles` (names of books and set phrases that are left alone), `banned` (patterns), `terms` (words that must be explained first).
- `"nolint": true` in `book.json` switches the checks off. Use it only for a list of old mistakes, such as `basic/ledger`.
