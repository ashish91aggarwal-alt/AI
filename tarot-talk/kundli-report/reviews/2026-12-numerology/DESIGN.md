# Numerology chapter: design (9 Dec 2026)

Owner asked: add numerology as a full chapter, with a name-spelling check, phone and vehicle number checks, and a "whole reading according to numerology which syncs with our jyotish report. No contradiction."
Akashic records: owner chose to leave them out (they cannot be read from birth details).

## Research (sources checked 9 Dec 2026)
- Indian practice reads three numbers together: mulank (day), bhagyank (full date), Chaldean name number (astromedha, daanyam, astrotalk). Chaldean is the Indian default (Cheiro); compound numbers 10–52 are read before reducing.
- Lo Shu grid (3×3, 4-9-2 / 3-5-7 / 8-1-6): digits of the birth date placed by value; Indian sites also add mulank and bhagyank. Missing numbers = areas to work on; repeated = strong; three in a line = "arrow". Sites sell crystals / feng-shui items for missing numbers.
- Personal year = birth day + birth month + current year, reduced (already in the engine, report.js:298). Personal month = personal year + month.
- Mobile number: add all 10 digits, reduce; judge the total against mulank and bhagyank (friend / neutral / enemy planet). Commercial sellers push "buy a lucky number" (₹500–₹24,000).
- Name correction: change spelling, compare totals; responsible sites say try informally, never a legal change on numerology alone.

## What the chapter will hold (Part 2, chapter "Your numbers", replaces the short one)
1. Core numbers: mulank, bhagyank, name number (Chaldean, with compound 10–52 short meaning). Pythagorean shown once as a side note only.
2. Lo Shu grid drawn as a 3×3 table from the birth date (+ mulank, bhagyank, the Indian way). Missing numbers, repeated numbers, arrows present / missing. Each missing number gets one free behaviour step (e.g. missing 4: a fixed daily routine).
3. The numbers reading: nature (mulank), direction (bhagyank), how the name supports them, strengths and work-ons from the grid.
4. Personal year now and next, and the personal month for the next 12 months as one short line each, placed beside the jyotish year.
5. Friendly numbers and hard numbers (from planet friendship of mulank and bhagyank).
6. Name-spelling check (only when the intake gives the spelling the person uses daily).
7. Phone number check and vehicle number check (only when given in the intake).

## Sync rules (no contradiction with the jyotish report)
- S1 One verdict per planet. Every number maps to a planet (1 Sun … 9 Mars). If Part 1 gives that planet a remedy (calm or strengthen), the numerology text may not call it "lucky", "strengthen", "use more of"; it says "this number's planet is already looked after in your plan". Gate checks this (reuse the Part 2 one-verdict check).
- S2 No new actions. Numerology adds no prayer, fast, daan, mantra or purchase. Only free behaviour steps, and only ones that do not repeat or fight a Part 1 step.
- S3 Days and colours come from one place: "Favourable basics". Numerology does not print a second set of lucky days/colours.
- S4 Personal year/month lines are themes, not events. They obey all bans (death, disease, accident, divorce, guarantee, windfall, health). If the person has loans, a "new start / money" personal year line carries "With your loans:" like the money chapters. Where the jyotish year for that month says "hold"/"Better*", the numerology month line may not say "start / launch / invest".
- S5 Gem/crystal/feng-shui items: never suggested; one LEFT OUT line explains why (same reason as gems: costly, unproven, our practice).
- S6 Name check: suggests at most 2 spellings that sound the same, only for the name used daily (social media, visiting card, signature on new things). Always says: "Do not change legal documents for numerology." Suggested only when the name number's planet is an enemy of both mulank and bhagyank planets; otherwise "your name fits; no change needed". Never a spelling whose planet Part 1 calms.
- S7 Phone / vehicle: verdict fits / neutral / pulls against. Never "buy a new number". If it pulls against: "no need to change; if you change your number anyway one day, totals X, Y suit you." Shown masked (only last 4 digits). Vehicle: digits of the plate only.
- S8 Secular mode: numerology stays (no deity words).
- S9 Caps: chapter ≤ 1,500 words; Part 2 cap stays 12,000.

## Data and privacy
- New optional intake fields: "Name you use every day (exact spelling)", "Mobile number", "Vehicle number". Not stored in repo, docs or memory; fixtures fictional.
- Report prints only last 4 digits of phone and vehicle.

## Tests and gates
- Unit tests: Lo Shu placement, arrows, personal year/month, phone total, name totals (known worked examples from the sources).
- guide_gate checkNumerology: S1 (no "lucky/strengthen" for a Part 1 planet's number), S2 (no prayer/fast/daan words in the chapter), S3 (no second day/colour list), S4 bans + debt note, S5 (crystal/feng shui only on LEFT OUT), S6 ("legal documents" line present when a name check runs), S7 (no "buy", only last 4 digits), caps.
- client_gate: 9 people incl. one with phone + vehicle + daily name; negative tests in test_guide_gate.
- plan_snapshot identical (Part 1 untouched).
- Independent review (fresh agent) of this design, then build, then judge panel.

## Independent review (fresh agent, 9 Dec 2026): approve with changes — all taken into the design
Must-fix, now part of the build:
1. Own 1–9 numerology friendship table incl. Rahu 4 and Ketu 7 (Cheiro: 1↔4, 2↔7), unit-tested; not the 7-planet FRIENDS/ENEMIES.
2. Numbers whose planet Part 1 calms are dropped from friendly numbers, suggested spellings and phone/vehicle "totals that suit you".
3. A number whose planet Part 1 strengthens, or the Favourable-basics ruling planet, is never "hard"; shown as neutral.
4. Mulank/bhagyank planet that Part 1 calms: nature text gets "already looked after in your plan", no praise to increase it; gated.
5. Personal year 1/5/8 in a jyotish "care" year (Saturn, sade sati, dasha strain) is softened to "prepare, small steps".
6. Personal year runs Jan–Dec; one line says the varshphal year runs birthday to birthday.
7. checkNumerology maps digits and number words to planets before the one-verdict check.
Should-fix, also taken: Lo Shu labelled "the Indian way adds mulank and bhagyank", zeros ignored; phone strips +91/0 and needs 10 digits; vehicle digits only; no name check for minors; married women: the name she uses daily, no surname push; no 6+ digit runs other than the date anywhere in output/logs (gate); ban "lucky number seller", "number plate change", "paid numerology", "₹" in the chapter; Pythagorean only as a "treat lightly" note; seven negative fixtures listed by the reviewer.

## Build and judges (9 Dec 2026)
- Built: src/numero.js (chapter), fullread.js hook, intake fields (daily name, mobile, vehicle; form + intake_to_args.py), CLI --daily-name/--phone/--vehicle, guide_gate.checkNumerology (+ in client_gate), 17 negative gate cases and maths tests in test_guide_gate.js.
- Judges round 1: 4–5/10, not fit (number groups ignored jyotish verdicts; two names unexplained; totals vs 4 shown digits; boilerplate "jyotish year asks patience").
- Fix: every number 1–9 in one group, jyotish verdict first (remedy / conduct / too much / left as it is / support), numerology friendship only for neutral planets; Lo Shu 3+ repeats = already strong enough; both name numbers shown; "all 10 digits (only last 4 shown)"; year softened only when the jyotish reading calls that year demanding and no year chart reads growth; months with Part 1 dates say those come first.
- Round 2: Neeti 8/10 fit; Kiran 7/10 (Moon "left as it is" vs "sits well"). Fixed with a "left as it is" group and a gate rule. Round 3: Kiran 9/10, fit; no contradictions.
- Left (polish): mulank text is the same for everyone with that number; could tie it to the planet's house.
- Gates: client_gate, content_gate, test_guide_gate, test_model (retro 1 pre-existing), batch a–d, domain model, remedy bank, remedy_why, intake, sweep 60 (no HARD), plan_snapshot identical.
