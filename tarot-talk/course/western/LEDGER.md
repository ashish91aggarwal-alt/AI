# Mistakes found while making the Western course
| Mistake | Fix | Check |
| --- | --- | --- |
| A number in one Hinglish line differed from the English line. | The line was corrected. | `translate.py apply` compares the numbers of every line |
| One table called the same thing "natural ruler" and "natural planet". | "Natural planet" everywhere. | Search |
| Book and chapter titles got "aur" for "and" in the Hinglish source lines. | English titles restored. | Search of all source lines |
| Tables and drills used "ruler", "baitha hai", "umar", "hisaab" where the Hinglish text says "lord", "hai", "age", "calculation". | One word for one thing in the library files. | Search |
| "Pakka hai" was used for stable things and reads like a promise. | "Strong" or "stable". | Style check of the kit |
| Practice answers used unnatural first person forms. | Plain instructions with "kijiye". | Reading |
| Contents and one sheet list ran over by one to three lines onto a new page. | Tighter lines, page numbers no longer wrap. | Low fill list of the build |
| The first quick notes held only a selection, so topics, combined results, mistakes and points were missing. | Every topic is printed from the main course. | The build stops if a chapter is missing in the notes |
| One combined result joined two conditions that cannot be true together. | It was replaced. | Reading all computed sums |
| Tables about one made-up person came into the notes as general meanings. | They are listed as WORKED and left out. | Reading |
| The subject chapters gave no remedies, and free advice could grow without limit. | One fixed set in Chapter 38, and every other place gives only its numbers. | The build resolves each remedy number |
| The body map in Chapter 27 carried a column of habits that worked as remedies outside the fixed set. | The column was removed. | Search for "habit" |
| "Gochar" was used in Hinglish sentences. | "Transits", with gochar only in the step title. | Style check of the kit |
| Three client chapters opened with a nearly empty page. | A table on where to look for these questions. | Viewing the pages |
| The Ascendant of one client (Kunal) stood 0°08′ from the edge of a sign, so one minute of birth time changed the sign. | The birth time was moved by ten minutes, and dates and tables were made again. | A list of all Ascendants and Moons from `west.json` |
