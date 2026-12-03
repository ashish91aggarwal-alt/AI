# Kundli report (Tarot Talk By Sakshi)

One JavaScript engine that builds a sectioned kundli report from a person's details. The same file runs the web page (`site/`) and the skill CLI (`dist/make_report.js`), so both give the same report.

- `src/` data tables, chart maths, report builder, renderer. Edit here only.
- `node build.js` writes `dist/kundli_engine.js` (needs `npm i` once for astronomy-engine).
- `node test_math.js` compares positions with Swiss Ephemeris on 600 random moments.
- `node test_model.js` compares full charts with the Python model in `../astro-engine` on 400 random charts. Release gate: 0 mismatches in lagna, sign, house, nakshatra, dasha lord.
- `TEMPLATE.md` is the fixed section plan. `SKILL.md` is the skill text.

The report is traditional guidance for reflection, not a tested forecast. Never commit a real person's birth details here. Test data is random.
