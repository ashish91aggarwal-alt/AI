# Course kit: builds every Tarot Talk By Sakshi course as an A4 PDF
**This is the one kit for every course. The copy in the repository (branch `main`) and the copy in the shared project folder are the same. Merge the latest `main` before you start, use the kit as it is, and do not copy or edit it on a course branch, because those edits caused every merge conflict of 23 December 2026. If your course needs a change here, ask the thread of the basic course. Parts that only one course needs go into that book's own `draw.js`, `comps.js`, `facts.js`, `drills.js`, `book.css` and `style.json`.**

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

## Condition lists: "if this is present, it means this"
Ashish asked for this on 23 December 2026, in every topic of every course: an exact condition and its exact meaning, an extensive list, special combinations, and weighing. Every course uses this one format. `example-lists/` shows it in English, in Hinglish and with the practice drills. Build it and look at it before you start.

```
%list marriage-lord | The lord of house 7
!if {L7@9} :: The person is kind to the partner, and marriage brings growth and new work. ~~ {malefic>L7} ^ Brihat Parashara Hora Shastra 24.81 =+3
!if {Mars@7} :: Both partners react quickly, so small matters become quarrels. ~~ {benefic>7} ~x {Mars=own or Mars=exalted} ^ Phaladeepika 8.8 =-2
!combo {L7@7 & Jupiter@7} :: The partner is a friend and an adviser. ^ Brihat Parashara Hora Shastra 18.1 =+4
!if The kitchen is in the south-east :: Fire is in its own direction, so the meaning is good. ^ Common tradition =+3
```
One line is one condition. Lines that follow each other become one table. The order inside a line is fixed: `!if` or `!combo`, the condition, `::`, the meaning, the marks, `^` and the source, `=` and the points.

| Part | What to write |
| --- | --- |
| `%list name \| Title` | starts a list. The name is used by the lines below and is never used twice. The title is optional. With two lines (`%list name \|\| Title`) it is printed only in the quick guide. Without a title the quick guide uses the heading above the list |
| `{code}` | the condition as a code. The builder prints it as a sentence in English or Hinglish and can test it in a chart, so one condition always has the same words. Add your own words after the brace if you want other words: `{Mars@7} Mars sits in the house of marriage ::` |
| no braces | a condition in your own words, for tarot, Vastu, Lal Kitab, western orbs and everything that has no code |
| meaning | one or two complete sentences. The first sentence must be enough alone, because the worked readings, `%listtop` and the practice book print only that one. `%guide` prints the whole meaning |
| `~+` stronger, `~~` weaker, `~x` cancelled, `~!` please note, `~n` note | what changes the meaning, as a code in braces or in words. When the code is long, write `~x {code} \| own words`: the builder tests the code and prints the words. **Do not write that the planet itself is strong or weak**, because that rule counts for every line |
| `^ source` | the outside book with verse or page, or `Modern practice`, or `Common tradition` |
| `=+3`, `=-2`, `=~1` | the points: support, pressure, or mixed (counts on both sides) |

**Codes.** Join parts with `&`, write a choice with ` or `, and put `!` before a part that must be absent.

| Code | Meaning |
| --- | --- |
| `Mars@7`, `Mars@1,4,7`, `L7@6`, `malefic@7`, `benefic@7` | a planet, the lord of house 7, a malefic or a benefic is in this house. Also `@angle`, `@trine`, `@difficult` (6, 8, 12), `@growth` (3, 6, 10, 11) |
| `Mars@Cancer`, `Moon@Rohini`, `Moon@Rohini pada 2`, `Lagna@Rohini` | in a sign, in a nakshatra, in a pada of it, the rising degree in a nakshatra |
| `Saturn@Moon8` | in house 8 from the Moon (also from Sun, Venus, Jupiter, Saturn, Mars, Mercury) |
| `Saturn>7`, `Jupiter>L7`, `Saturn>Moon`, `benefic>7` | looks at a house, a lord, a planet |
| `Moon+Saturn`, `L5+L9` | sit together |
| `L1<>L9` | exchange signs. An exchange or two lords together can be a `!combo` alone, and an exchange takes the place of the two lines "lord in house" when it is weighed |
| `Venus=strong` | also middle, weak, exalted, own, debilitated, friend, neutral, enemy, combust, retrograde, vargottama. Strong, middle and weak come from the score card |
| `7=empty`, `rising=Cancer`, `rising=dual`, `moon=growing` | an empty house, the rising sign or its movement, the growing or shrinking Moon |
| `D9:Venus=exalted`, `D9:L7@6,8,12`, `D9:birthL7@6,8,12` | the same in a zoom chart that is in `charts.json` (D7, D9, D10). Be careful: `L7` here is the lord of house 7 **of the zoom chart**, and `birthL7` is the lord of house 7 of the birth chart |
| `dasha=L7`, `dasha=Venus` | this dasha or antardasha is running |

**Where the meanings come from.** Never invent one. Ask the engine first: `python3 conditions.py "L7@6"` prints every rule of our books about this condition, `python3 conditions.py "Mars@7" "L7@8"` prints the rules that need both (use this for special combinations), and `python3 conditions.py --words "kitchen.*south-east" --field vastu` searches in the words. Take the meaning that most books share, write it in your own complete sentences, and cite the book. A line marked SOFTEN is harsh: say its real topic in a safe way or leave it out. Text about death, illness, the character of a wife, caste or the sex of a child never goes into a list. A meaning that is only used by astrologers today gets the source `Modern practice`.

**Points.** The same ladder in every course, so that lists of different courses can be compared.

| Points | In a birth chart | In other systems |
| --- | --- | --- |
| 3 | the lord of the house of the question: its place, its company | the main factor: the main card, the main zone of the plot, the sub lord, the karaka of Jaimini |
| 2 | a planet in that house, two planets together | something that sits in that place: a supporting card, an object in the zone |
| 1 | an aspect, the natural ruler, a sign, a nakshatra, a transit | a small hint |
| 4 | a special combination: its heaviest part and one more, and never more than 5 | the same |

**Weighing: the same five steps in every course.**
1. Write every condition that is present. Leave out what you cannot see in the chart. A condition that stands in two lists is counted once.
2. When a special combination is present, its single parts are not counted again. Write the combination with the same codes as the single lines, so that the builder can do this too.
3. Correct the points by 1. A strong planet gives 1 more point of support or 1 less point of pressure, and a weak planet does the opposite. "Stronger" and "Weaker" work in the same way. The change is never more than 1, a line that is present keeps at least 1 point, and a cancelled line has 0. A special combination changes only through its own marks.
4. Add the support and add the pressure. When one planet gives both, only the difference stays. Two different planets do not cancel each other, and each one gives its result in its own dasha (Brihat Jataka 8.23).
5. When one side is double the other or more, it is the answer, and the smaller side is the "but". Otherwise both are true: say the bigger side first and use the dasha to say when. With fewer than 3 points in all, say that the chart shows too little.

The points tell **what** to say. The three votes of the basic course (birth chart, zoom chart, time) tell **how sure** you are. Use both.

| Line | What it makes |
| --- | --- |
| `%reading chart=meera list=a,b` | the worked weighing of a chart: every line of these lists that is true, its points, the sum and the answer. Nothing is typed by hand |
| `%reading list=a rows=1,3 up=3 down=1 off=2` | the same for lists in free words: numbers of the lines that are present, and which are stronger, weaker or cancelled |
| `%housesum chart=meera` | support, pressure and answer of all twelve houses in one table. The book needs lists with the names `house1`, `lord1` to `house12`, `lord12` |
| `%guide ch=24` | everything of one chapter for the quick guide, see "Quick guide" |
| `%listtop list=a,b n=8` | short table for the quick guide: the lines with the most points. Also `ch=24` for all lists of a chapter |
| `%drill condmean list=a n=8 seed=1` | practice: write the meaning of each condition. `high=62` makes every row 62 pixels high, so that there is room to write |
| `%drill condfind list=a,b chart=divya n=8` | practice: which of these conditions are in this chart |
| `%drill condweigh list=a,b chart=divya rows=6` | practice: find, weigh and answer, with the full answer |

In `book.json` of the quick guide and of the practice book set `"mainBook": "../en"` (or `"../hi"`), so that they print the lines of the main book and can never differ from it.

After a build the program prints how many condition lines every chapter has and which chapters have none. A line without a source, points or a known code stops the build. In a second language `translate.py` copies the codes, sources and points, so only the meaning needs words.

## End of a chapter: combined results, common mistakes, points to remember
Ashish asked for this on 23 December 2026. Every chapter with condition lists ends with these three parts, in this order. Write them in the **main book**. The builder prints the headings, so do not write one yourself.

```
!together {L7=strong & Venus=weak} :: The marriage itself stands well, but the couple has to show love in small daily ways. ^ Modern practice
!together Support and pressure are close to each other :: Say that both are true. Use the dasha to say when each one is felt. ^ Modern practice
!mistake "Mars is in house 7, so the marriage will break." :: One line is never an answer. First look for Jupiter and for the lord of house 7.
!point House 7, its lord and Venus are read together.
```

| Line | What to write |
| --- | --- |
| `!together` | what several conditions say when they come together or disagree: codes as in a condition line (two or more), or your own words. It has a source and no points, because each condition already has its points in a list. Every chapter needs the cases "support is much bigger", "pressure is much bigger" and "both are close", in the words of its topic, and the pairs that disagree most often |
| `!mistake wrong :: right` | what a beginner says or does, and the right way |
| `!point` | one sentence that the student should know by heart |

A chapter without condition lists needs only `!mistake` and `!point`.

## Quick guide
The quick guide has every topic of the main book, always in this order: conditions with meaning and points, special combinations, combined results, common mistakes, points to remember. One line prints all of it from the main book, so the two can never differ:

```
@sec Marriage
%guide ch=24
```

- `ch=24,25` puts two chapters under one heading. `skip=name,name` leaves out lists, for example worked lists of one person.
- The first line names the lesson and its page: "Full lesson: Chapter 24, page 26 of Volume 2". A complete build of the main book without mistakes writes the pages into its `pages.json`, so **build the main book first** and commit that file.
- Four or more lines that differ only in the house, the sign or the planet become one short table ("The lord of house 7 is in", "Jupiter looks at"). The whole meaning is printed with every mark of the line: "Stronger", "Weaker", "Cancelled", "Please note" and "Note".
- A line that stands in two lists of the chapter is printed once.
- A page reference such as `{p13}` cannot be used in these lines, because the page belongs to the main book. The build stops and shows the line.
- You can put short tables of your own ("Look at", "Ask", "Send to", "Never") between `@sec` and `%guide`.
- The build stops when a chapter has no `!together`, `!mistake` or `!point`, and it writes only a draft when a chapter of the main book is missing in the guide. Chapters that do not belong there (final test, glossary) are named in `book.json`: `"guideSkip": [39, 41]`.
- `example-lists/en-guide` and `example-lists/hi-guide` show it.

## Remedies: one fixed set for every course
Ashish asked for this on 23 December 2026: "There shall be set of remedies possible in the course guide so student dont go beyond that in that course." Every remedy of the course is one `!rem` line in the **main book**, in the chapter of its topic. The builder numbers it with the chapter (23.1, 23.2) and prints a table. `example-lists/en/02.txt` shows it.

```
!rem moon-phone | {Moon=weak} :: Put the phone in another room at 10 o'clock at night. ~w The Moon is the natural ruler of sleep and of the mind. ~d Do it for 40 days. ~! If the sadness stays for two weeks, see a doctor. ^ Phaladeepika 2.2
!rem talk-15 | The family does not talk in peace :: Sit together for 15 minutes without a phone. ~w House 4 shows the peace of the home. ~d Do it on six Sundays. ^ Modern practice
```

| Part | What to write |
| --- | --- |
| `moon-phone` | the name of the remedy for the builder. It is used once, and the reader never sees it |
| `{code}`, words, or `{code} words` | when it is needed. With both, the code is checked and the words are printed |
| after `::` | what to do, as one or two complete sentences |
| `~w` | why it fits. Every remedy needs it |
| `~d`, `~!` | how long, and what to be careful about |
| `^ source` | the outside book, `Common tradition` or `Modern practice` |

A remedy is free or cheap, safe, small and easy to measure (`RULES.md`, part 3). A gemstone or a price stops the build. Old remedy tables of a chapter are rewritten as `!rem` lines, so that no remedy stands outside the set.

A `!remedy` box or a sentence that repeats a remedy names its number: `{r:moon-phone}` prints 23.1. The report of the build shows every `!remedy` box without such a number, because it may stand outside the set.

In the quick guide, `%guide ch=23` ends with a short table of the remedies of that chapter. `skip=remedies` leaves the table out, for example directly before the complete set. One page of the guide holds the complete set, with the sentence that the student never goes beyond it: `@sec The remedies of this course` and `%remedyset`.

## A complete consultation
Ashish asked for this on 23 December 2026: several clients from real life in every course (a young person who chooses an occupation, a lady with a problem with her in-laws), each with chart making, chart reading, gochar, main and internal dasha (mahadasha and antardasha in our books), answers to the questions, weighing and remedies. It starts on a new page and always has these nine parts in this order. The builder prints their headings.

```
@client anita | Anita, 51, runs a home of five people | I get tired very easily. Is everything all right?
%step ask
Two or three sentences about her life, and what she wants to know.
%step make
%make chart=anita
%step read
| Where we look | What we see | What it means |
%step dasha
%dashas chart=anita
What these two periods mean for the question.
%step gochar
%gochar chart=anita
What the transits add.
%step weigh
%reading chart=anita list=health,health-combinations
%step answer
!ask Low | Do I have an illness? :: A chart cannot answer this, and a doctor can. Please have a full check-up this month.
!ask Medium | Will my energy come back? :: Yes, but slowly, so begin with your sleep.
%step remedy
%pick moon-phone :: Her Moon carries the work of the whole family. || sun-light :: Her Sun needs a quiet start of the day.
%step close
!example "The last words to the client."
```

| Line | What it makes |
| --- | --- |
| `@client name \| Name, age, work \| first question` | the head of the consultation, with its number. Every client has a name of its own |
| `%step ask` ... `%step close` | the numbered headings: ask, make, read, dasha, gochar, weigh, answer, remedy, close. `%step read \| Your title` changes a title. A part of your own gets its own name: `%step plot \| The plan of the house` |
| `%make chart=anita` | birth details and app settings, the chart, and a table that counts the house of every planet by hand |
| `%dashas chart=anita` | mahadashas and antardashas with dates, house, houses they own and strength, and the houses that are active. `n=5` rows, `back=2` earlier main dashas |
| `%gochar chart=anita` | Saturn, Jupiter, Rahu and Ketu from the rising sign and from the Moon, with the result, and the next change of Saturn and Jupiter. `date=2027-07-01` for another day, `planets=Saturn,Mars` for others |
| `!ask High \| Question? :: Answer.` | a question with its answer and the confidence. Leave out `High \|` where a course has no votes |
| `%pick name :: why it fits this client \|\| name :: why` | the remedies of this client. Only names of `!rem` lines work, so nobody can go beyond the set |
| `%clientlist`, `{c3}` | table of all consultations with their pages, page of consultation 3 |

Nothing in the tables is typed by hand. New people come from `people.json` (`charts.py`, then `score.py`). `transits.json` holds the sign of the slow planets from 2024 to 2036 (`transits.py`). A course with its own system adds its own tables (`%data`, `%drill`, `%kundli zoom=D9`) in the same nine parts.

The build stops when a consultation has a missing part, a wrong order, fewer than two questions or no remedy. In the quick guide write `@sec Clients of the course` and `%clientguide`: every client with the questions, the answers and the remedies. A guide without `%remedyset` or `%clientguide` is only a draft when the main book has remedies or clients.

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
- `python3 conditions.py`: what the books of the engine say about a condition, see "Condition lists".
- `reference.js`: the ready reference tables (dasha pages, nakshatras, transit dates, quick lists), printed with `%data`.
- `python3 sources.py <book folder> <source list folder>`: writes the list of outside books and the verses that the pages use. A Hinglish source list needs its fixed sentences in `text.json` (see `basic/hi-sources/text.json`).
- Second language: `cd ../basic; python3 ../kit/translate.py todo en hi 0-41` prints every line that still needs words, as `chapter.line text`. Put the new lines in a file in the same form and run `python3 ../kit/translate.py apply en hi lines.txt`. Marks, charts, numbers and tables are copied by the program, the words are kept in `hi/words.json`, and a missing line or a changed number is reported.
- `style-en.json`, `style-hi.json`: `spelling` (word that is not allowed, and the word to use), `titles` (names of books and set phrases that are left alone), `banned` (patterns), `terms` (words that must be explained first).
- `"nolint": true` in `book.json` switches the checks off. Use it only for a list of old mistakes, such as `basic/ledger`.
