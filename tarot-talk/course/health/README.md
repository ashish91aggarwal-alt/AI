# Health Astrology course

- `en/` and `hi/`: chapter text 00 to 41, English and Hinglish. Keep both in step.
- `health.py` makes the chart facts (`charts.json`, `health.json`, `score.json`); `facts.js` turns them into tables.
- The builder is the shared course kit, which is not part of this folder. Copy `/mnt/project-files/astro-course/course-kit/` (kit and basic) beside this folder as `../kit` and `../basic`.
- Build: `export NODE_PATH=$(npm root -g); node ../kit/make.js en` or `hi`. A `-draft.pdf` means that messages are left to fix.
- Finished PDFs: `/mnt/project-files/astro-course/health-course/`.
- `hi/style.json` allows the words Shastra, Prashna and Gochar, because they are parts of book titles.
