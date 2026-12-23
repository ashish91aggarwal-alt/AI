# Beginner Jyotish course PDF (sample stage)
10-page sample of the planned ~620-page course, plus a second design style for the Shani lesson (pages 11-12). Waiting for Ashish's approval of design, language, depth and contents before the full course is made.

- `content.js`: rules and lesson text, each with its book source. `build.js`: page layouts. `draw.js`: charts and diagrams. `style.css`: both styles.
- `example.py`: works out the made-up example chart with the astro engine, writes `example.json` (needs pyswisseph in a venv).
- Build: `npm i && NODE_PATH=$(npm root -g) node build.js` writes `out/sample.pdf` and fails if any page overflows or body text is under 12 pt.
