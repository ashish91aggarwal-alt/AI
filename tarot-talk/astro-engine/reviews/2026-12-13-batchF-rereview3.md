# Batch F re-review, round 3 (final check, 13 Dec 2026)

Commit under review: 65bd166c (fixes). HEAD 34af7366 only touches board.json.

**Verdict: FAIL.**
- 4 of the 6 items are fixed. 2 are only partly fixed.
- The A5 fix brought back an empty area, the very thing item 1 of round 2 had fixed.
- There is one new audit/engine disagreement (Ketu dog).
- A care-only area skips the balance check entirely.

## Gates (run from astro-engine/)
- `N_CHARTS=10 python3 tests/test_remedy_conflicts_f.py`: PASS on 53 lines, and the shared audit with excess texts finds no empty area.
- `N_CHARTS=5 N_READINGS=15 python3 tests/test_remedy_conflicts.py`: PASS. Completeness 53/55 (the 2 missing items need the 1952 book).
- dist/kundli_engine.js was not rebuilt. `git status` is clean.
- Both gates pass, but they miss the problems found below, because their samples are too small.

## Probes (in /tmp/work/rr3)
- **p9.py** (seeds 313 and 4242): 2 x 40 readings, 120 areas.
  - Areas cycle through money_income, debt_loans, legal_disputes, marital_harmony, children_conception, career_job, plus two 3-area mixes.
  - Texts: 'I over-shop and love perfume', 'I get angry very fast and I took loans', and ''.
- **p10.py**: tells apart a duplicate inside the remedy list from overlap with `practice`.
- **dbg28.py**: raw lines before reconcile.
- **p12.py**: care-only children area with the over-shop text.
- Held lines are dumped in held_313.json.

## Totals (both seeds, 80 readings, 120 areas)
- Audit hits (RA.audit): 0 with seed 313, 2 with seed 4242. Both are Ketu dog lines (see N1).
- Empty areas: 1 (seed 313, reading 30, money_income, over-shop text).
- Two different Lal Kitab upay for one planet: 0.
- Duplicate practice inside one area's remedy list: 1 (seed 313, reading 28, children_conception, a care-only area).
- Excess was detected:
  - Venus in 17 of 27 over-shop readings
  - Mars in 11 of 26 angry readings
  - It is only set where the planet presses on an asked area, so the missing cases are by design.

## The 6 must-fix items from round 2

### 1. "lal" tag — FIXED
- The tag is now "lal rang".
- The round 2 case "Lal Kitab: Offer sweetened milk at the roots of a banyan tree" (Mars calm, no daan): gate_line gives None, and there are no audit hits.
- No "lal" hits in 80 readings.

### 2. A5 in the engine — PARTLY
- Good: no planet had two Lal Kitab upay in 80 readings.
- Bad 1: `one_lal_kitab()` runs after `reconcile()`, so it can undo the "never an empty area" rule. Seed 313, reading 30, money_income ("I over-shop", Venus excess) ended with `remedies: []`:
  - Sri Suktam and Kanakadhara were held because they feed Venus.
  - Ketu was held because it has no prayer.
  - The only line left, "Lal Kitab, for Venus in your 12th house: Show your spouse love, respect and honour", was then held because "the planet card's line is kept".
- Bad 2: the card line that won is "Venus in house 12: Serve cows; give in charity". Venus is calm with daan_ok False, so the card itself says "No daan for this planet".
  - This is exactly the N1 case from round 2, and it is still not caught.
  - "Serve" is not a giving verb.
  - "give in charity" is a giving clause, but it names no Venus item, so gate_line returns None.
  - The result: a good conduct line was wrongly held in favour of a line that breaks the balance rule.

### 3. Comma lists and "रखें" — FIXED
- These are now one giving clause and are held for a calm planet with no daan:
  - "Give food, black sesame or mustard oil" (Saturn)
  - "Give a blanket, coconut or black urad" (Rahu)
  - "Give rice, milk, white cloth or water" (Moon)
- These are still split correctly:
  - "Avoid shortcuts, give mustard oil"
  - "Respect elders, give jaggery"
- "ध्यान रखें" and "माँ को खुश रखें" no longer match. "चांदी का टुकड़ा रखें" and "घर में चांदी रखें" do.
- Minor: "Bury sweets or honey" still passes for Venus.

### 4. Tests — FIXED
- test_remedy_conflicts.py now reads 5 texts, including over-shop and angry/loans.
- test_f uses `_RA.GIVE`, `_RA.KEEP` and `_RA.FAST`, plus `_planet_items` for the card daan.
- Cosmetic: the unused `_OLD_*` regexes are still in test_f (lines 17, 19, 21).
- The sample sizes are too small to catch the empty area or the Ketu A1 hits. Seeds 313 reading 30 and 4242 readings 3 and 19 would make good fixed regression cases.

### 5. Hanuman Chalisa dedupe — PARTLY
- Good: `_pkey` dedupes by practice name. No duplicates inside any scored area's remedy list in 80 readings. The round 2 case D, legal stotra next to "Calm Mars: Hanuman", is gone.
- Bad: when children_conception is asked alone, the area is `score_mode=care_only`. So `BAL.decide` returns `{}`, and `reconcile()` returns at `if not dec`: no dedupe, no excess check, no gate.
  - Seed 313, reading 28 shows two Hanuman Chalisa lines: "Support Mars: Hanuman (Hanuman Chalisa)…" and "Calm Saturn: … Hanuman Chalisa…".
  - The angry text is ignored.
  - p12: with "I over-shop and love perfume", 2 of 12 children-only readings show "Support Venus: Lakshmi (Sri Suktam)…; keep the home clean and fragrant". That line feeds the excess Venus.
  - `RA.audit` returns 0 there, because there is no balance to check against.
- Note, not a defect: in 32 of 60 areas the jyotish remedies and `areas[].practice` share a stotra (for example Hanuman Chalisa, Rin Mochan, Aditya Hridayam). But practice appears only in render.js (the full report) and jd.remedies only in client.js. The two never sit on the same page.

### 6. Area practice, life_plan audit, and Jaimini ishta — FIXED
- `_lines` now yields `practice` lines (tagged role area_practice) and `items` lines, which covers life_plan.
- remedy_universe gives the ishta `use: "mention only…"`.
- client.js adds "balance: no prayer for X now, so mention only" when prayer_ok is False.

## New problem
- **N1. Engine and audit disagree on "feed a stray dog" (seed 4242, readings 3 and 19, marital_harmony).**
  - The line is "Support Ketu: Ganesha on Tuesdays or Saturdays; and feed a stray dog."
  - Ketu is set to strengthen with daan_ok False.
  - `reconcile` keeps lines of kind "support" as they are, without gate_line.
  - The new "dog" → Ketu tag makes `audit()` flag A1.
  - Either the engine or the audit is wrong. The tests will fail on some seeds.

## Held lines (seed 313: 155 held; one example per reason reviewed)
- Wrongly held: 1. "Show your spouse love, respect and honour" (Venus calm, reading 30), held by one_lal_kitab for a card line that breaks the rule (see item 2).
- Borderline:
  - "Sun in house 9: Keep and use the family's old brass vessels; do not sell them" is held as "building Sun". It keeps what the family has; it does not add anything.
  - "Moon in house 2: Give silver or rice; respect your mother" is held whole, so the conduct half is lost too.
- Everything else follows the decision:
  - "no prayer" held only when prayer_ok is False
  - "giving away X's things" held only when daan_ok is False
  - "feeds" held only for Venus or Mars excess
  - keep or wear held only when the planet is not being built up
- Engine choices the owner may want to confirm:
  - Jupiter set to strengthen with prayer_ok False, which holds "Support Jupiter: Vishnu…" and kanya pujan
  - "Mars in house 6: Worship Ganesha" held as Mars prayer

## Remaining must-fix (max 5)
1. Make `one_lal_kitab` safe:
   - Only hold an area Lal Kitab line when the card's line was itself shown and passes gate_line.
   - Run the never-empty fallback after `one_lal_kitab`, or move `one_lal_kitab` inside the reconcile flow.
2. Hold a giving clause with no named item ("give in charity") for a planet whose daan_ok is False. Then "Venus in house 12: Serve cows; give in charity" is held for a calm Venus with no daan, and the card no longer contradicts its own "No daan" note.
3. Bring `reconcile` and `audit` into line for support lines: run gate_line on lines of kind "support" (e.g. "…; and feed a stray dog" for a Ketu set to strengthen with daan_ok False), or rewrite them to prayer only.
4. Care-only areas (children_conception alone):
   - Still apply the excess and feeds hold and the practice-name dedupe, even with no balance decision.
   - Make `audit()` say clearly when it ran with no balance, instead of silently passing.
5. Add fixed regression readings to the tests (seed 313 reading 30, seed 4242 readings 3 and 19, and one children-only reading with over-shop), so the gates catch these cases.
