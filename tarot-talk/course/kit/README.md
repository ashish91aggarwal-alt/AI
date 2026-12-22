# Course kit: builds every Tarot Talk By Sakshi course as an A4 PDF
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
| `%data planets` | table from the master list: planets, planets_full, exalt, signs, houses, strength, questions, questions_full, karaka, rising1 to rising12, rising_all, star, score_NAME, report_NAME, houses_NAME |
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
| `===`, `====` | new page if the page is half full, new page always |
| `%toc`, `%glossary` | contents and glossary |

House colours are fixed: 1, 5, 9 green; 4, 7, 10 blue; 6, 8, 12 red; 2, 3, 11 yellow. `p` (purple) and `n` (light brown) are free for anything else.
