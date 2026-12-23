# Career astrology course (Tarot Talk By Sakshi)
Independent course for a student who has done the basic course. 38 chapters in 7 levels, English and Hinglish editions.
- Text: `en/*.txt` and `hi/*.txt`, line for line the same. Writing rules: `../kit/RULES.md`; Hinglish word rules: `../kit/style-hi.json`.
- Charts and dates: `people.json`, `charts.json`; `python facts.py` (needs pyswisseph, numpy) writes `facts.json`; `check_examples.py` recomputes the example answers.
- Build: `export NODE_PATH=$(npm root -g); node ../kit/make.js en` or `hi`; one part only: `node ../kit/make.js hi 5-8 part`. PDFs land in `out/`.
- Transit tables run to 2032 and 2033; example windows cover 2027 and early 2028.
- Finished PDFs: `/mnt/project-files/astro-course/career-course/`.
