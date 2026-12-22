# Audit part 2: profession, career and wealth (2026-12-19)

Follows `AUDIT_CAREER_WEALTH_2026-12-19.md` (part 1). The owner asked for ten things to be resolved and gave these
rules: do not make up occupation-specific wealth differences, return Unknown where the sources are silent, do not tune
against validation data, and do not shape the engine around anyone's desired outcome. All charts used below are
seeded random charts or public data. No client data was used.

Versions: career_fit FORMULA_VERSION 2026-12-19.9, wealth WEALTH_VERSION 2026-12-19.8. The baseline
(rules/career_baseline.json) was rebuilt from 3,000 random charts.

## 1. What was asked, what was done, what stays open

| # | Ask | Done | Still open |
|---|-----|------|------------|
| 1 | Profession-specific wealth | `engine/profession_money.py`: each of the 41 lines gets its money exposure (capital, gives credit, income regularity, ways of working). It also lists which wealth readings the line leans on and any gain verse that reaches it. **No money score per line**, because the texts give none. | Exposure and "which readings matter" are our practical mapping (labelled). Gain verses name domains, not lines (see #8 below). |
| 2 | Asset creation / appreciation / preservation / access | `wealth.py` gives separate dimensions. **Creation** comes from the 4th lord: UK 4.10-11, BPHS 15, BR 4 and 13.9, Bhrigu, and JP 11.10 for its dispositor. **Preservation** comes from what touches the 4th house: UK 4.14, BR 13.7/13.11. **Appreciation and access always read Unknown**, with the reason given. The old "assets" key is kept for old callers. | No verse separates getting from keeping. The split is ours and is labelled (`asset_split_note`). |
| 3 | Combinations, dispositors, conflicts, cancellations | `engine/profession_combos.py` covers JP 15.57/59/66, BJ 14.2/14.5, BJ 19 + JP 8.50, BJ 23.6 and HS 24.30. Gain sources: JP 15.68/71 and Saravali 34.58-64. Cancellations: JP 15.6/15.7. Only combinations that hold at ±5 min are kept. Dispositor rules (JP 11.10) cover the 10th, 11th, 2nd and 4th lords. Conflicts with the planet-by-planet verdict are listed and never resolved silently. | Domain to modern line is our mapping (labelled per item). 13 of 41 lines can never be named by any combination we hold. Kalpadruma / BPHS 36 dispositor chains are not coded. |
| 4 | Divisional charts, birth-time control | Hora (D2) is added via BJ 21.4-5, using planet horas, which do not move with birth time. D9 (BJ 10 livelihood) and D10 stay behind the ±5 min equality gate. `time_margins` gives the minutes until the lagna changes in D1/D2/D9/D10 (±1 min, display only). | No verse in our corpus uses D10 or D4 for work or property. D60 needs nadiamsa tables we lack. |
| 5 | Rebuild the 50-year model | `life_path.run` now orders lines only by career_fit (verdict, then rank among random charts). The dasha only moves years *within* a line. Old profile keys still work through aliases. Robustness is checked with birth time moved ±15 min. | A lower line's single year can still score above a higher line's year. Lines are compared only by their overall level. |
| 6 | Wealth into the money channel and comparison | `profession-report`: the money map has a page "Earning, keeping and building, read separately". The pack carries `profession_compare`. The bands carry ties and each line's base rate; the 50-year report's opening page states the base rate. | Kundli JS report not touched (it does not use these Python modules). |
| 7 | Industry / function / structure / ownership / exposure | `profession_compare` keeps each one as its own column, next to the chart's work-structure reading. | Industry and function labels are catalogue data, not astrology. |
| 8 | Verse ids and condition tests | `engine/rule_registry.py` gives every wealth and structure rule its unique corpus ids. `tests/test_rule_conditions.py` has 87 cases: each verse condition met, then broken one at a time. It also checks that every id exists and that each item's book matches its id. `tests/test_career_part2.py` has 26 combination and gain cases. | `debt.malefic_in_6` and `ret.sav_2` have no single verse (labelled classical-gen). |
| 9 | Bias, instability, contradictions | Found and fixed: catalogue order broke ties, so 9 lines could never come first; skewed lines were favoured by mean/sd scoring; moolatrikona-sign lords were read as having no dignity; JP 15.66 could fire on a planet "touching" itself; old hand-set timing tables for ops/property/accounts. The remaining unevenness is measured and shown to the reader as a base rate (section 3). | The catalogue itself makes some lines come first far more often (about 11x between extremes). Top line holds at ±5 min in 66% of charts. |
| 10 | Held-out validation | Pre-registered test on the held-out half of the Open Gauquelin Database (10,022 people). The result is negative (section 4). | Wealth has no public dataset: its validity is **unknown**. |

## 2. Problems found in this round and their causes

- **Fixed occupational priors in the 50-year model.** The old `PROF` table gave each line its own planets and houses. The
  same 60 random charts that now spread across 33 lines all went to 8 old lines: teaching 19, creative 11,
  accounts 9, ops 6, property 5, engineering 5, logistics 2, sales 1. The cause was hand-set per-line tables written for
  one shortlist.
- **Ties broken by list order.** Lines with the same planets (e.g. apparel_stock / luxury_goods / events /
  performing_arts) got identical scores, and the stable sort always put the first-listed one ahead. Nine lines could
  never come first.
- **Skew.** The score `(raw - mean)/sd` favours lines with a long upper tail (nursing_care, apparel_commission). These
  are now placed by rank among the 3,000 random charts, interpolated, and put on the normal scale.
- **Moolatrikona.** `chart.dignity` returns "moolatrikona_sign" before "own". wealth.py only accepted "own", so Sun in
  Leo, Mars in Aries, Jupiter in Sagittarius, Venus in Libra and Saturn in Aquarius lost their dignity in five rules.
  This came from part 1.
- **Looser condition under a classical label.** BR 2.3 needs the lords combined. Links by aspect or exchange are now
  interpretation. BJ 21.4-5 originally counted only malefics; it now counts benefics as well, and a mixed chart is
  labelled interpretation.
- **Profession-specific money from our own mapping.** Gain verses name domains ("royal service", "ornaments"). Mapping a
  domain to a line made some lines "named" in almost every chart and others never. Each item is now labelled as our
  mapping. A line no gain verse can reach says "texts silent… covers this kind of work at all", never "no".

## 3. Before and after

300 random charts (`tools/audit_metrics.py`, the same births as part 1). Part-1 numbers are in the part-1 document.

| Measure | Part 1 before | Part 1 after | Part 2 now |
|---|---|---|---|
| Entropy of the top line (nats; max ln 41 = 3.71, or 3.66 for the 39 advisable lines) | 2.24 | 3.25 | 3.27 |
| Distinct top lines | 15 of 25 | 30 | 31 |
| Advisable lines that can never come first (ties shared) | — | 9 of 39 (list order) | 0 of 39 |
| Largest top-line share vs uniform | — | 3.1x (list order) | 3.3x (ties shared, so twins add up) |
| Top line unchanged at ±5 / ±15 min | 73% / 57% | 68% / 47% | 66% / 46% |
| Top-3 set unchanged at ±5 / ±15 min | 57% / 35% | 48% / 32% | 49% / 33% |
| 50-year winners, 60 charts (seed 11) | 8 lines; teaching + creative + accounts 39/60 | — | 33 lines (ties shared); most common 6/60 |

**Remaining bias, measured on 3,000 random charts (`line_rates` in the baseline):**
- The share of charts where each line comes first runs from religious 6.7%, apparel_commission 5.3% and
  nursing_care 5.2% down to accounts 0.9% and science 0.6%.
- Review 2 showed that ranking by score alone gives almost the same spread. So the cause is how many lines share each
  main planet (eight Mercury lines split Mercury's wins; Ketu has one line), not the scoring.
- Wins per main planet are more even but not flat (13 for Ketu, with one line, to 52 for the Sun, of 300).
- We did not re-tune the scores to flatten this. That would mean fitting to a target. Instead, the line's own base rate now travels with
  every result (career_fit rows, profession_compare rows, the pack's bands) and the 50-year report's opening page says
  it: "this kind of work comes first in 4.4% of random charts". design.py's band chart does not draw it yet.
- "Good" shares run from 18% (law, travel) to 30% (defence/sports). "Avoid" shares run from 33% to 43%.
- The highest "avoid" lines (apparel_stock, luxury_goods, food, agriculture) are raised by the stock-in-the-12th rule
  (an interpretation) and by the weak-planet demotion. Both are labelled in each line's reasons.

**Contradictions:** profession_compare flags:
- a line rated good whose main structure is not offered;
- a capital-heavy line rated good while own capital reads Against;
- a line rated avoid while a full-strength combination maps to it.

Across 40 random charts, no line rated good had every allowed structure rated Against. "No clear preference among ways
of working" is now a note, not a conflict.

## 4. Held-out empirical test (pre-registered)

File: `tools/profession_heldout_prereg.md`, then `tools/profession_heldout.py`, then `data/public/profession_heldout.json`
(both runs kept).
- **Split:** sha256(OGID) first hex 8-f. That gives 10,022 people in 9 occupation groups (religious has no usable
  times).
- **H1, the career ranking.** The true line's mean rank among the 10 study lines is 5.390. A within-year shuffle gives
  5.310 (z +2.9). A within-country-and-year shuffle (amendment 1, committed before it was run) gives z +3.4. So the
  ranking is **no better than chance**. True labels scored slightly *worse* than shuffled ones. The effect is tiny
  (0.08 of a rank), its cause is unknown, and it is **not** evidence of an inverse effect.
  Possible causes the shuffles do not remove:
  - registry time-of-day conventions;
  - season of birth by social class;
  - Gauquelin's per-volume sampling;
  - the 10-line restriction;
  - defence/sports always tying (3,283 people).
- **H2, combinations.** A stable combination named the true line for 10.3% of people. Shuffled labels gave 10.6%
  (p 0.92 year-shuffle, p 0.94 country-year). **No better than chance.**
- **Caveats:**
  - Part 1 had already scored the whole file once, with no tuning.
  - The first pre-registration was committed together with its first result.
  - The held-out half has now been scored twice, on two engine versions.
  - Nothing in the engine was changed because of these results.
- Both runs used formula 2026-12-19.7/.8; version .9 adds only the base-rate field and wording, and changes no ranking.
- **Wealth:** no public dataset, so its validity is unknown.

## 5. Tests (all pass)
- `tests/test_rule_conditions.py` 87/87.
- `tests/test_career_part2.py` 40/40. This includes 26 combination and gain cases, a tie check, a time-margin check
  against the real lagna, exposure coverage, no money score, and Unknown dimensions.
- `tests/test_career_wealth.py` PASS. Its snapshot was rewritten after reviews 1 and 2.
- `tests/test_career_fit.py` PASS.
- profession-report end to end on the fictional sample (run.py, path_report.py, checks.py): the rule-only gate passes.
  Only the client-declaration coverage gate fails, as expected with an empty declaration.

## 6. Independent reviews (fresh sessions, given the code, not our conclusions)
- **Review 1: accept with notes.** It raised 11 findings:
  - ties at the score cap;
  - gain-source asymmetry from our mapping;
  - BR 2.3 too loose;
  - old report tables;
  - the asset split not labelled;
  - combination rules untested, with a real JP 15.66 bug;
  - tautological tests;
  - hora counting;
  - the held-out wording and confounds;
  - time-margin accuracy;
  - wording.
  All were fixed or labelled in b537086.
- **Review 2: accept with notes.** It confirmed the scoring is even per line (6,000 fresh charts: mean about 0, sd
  about 1). Its findings:
  - "no fixed preference" was overstated, because the catalogue makes base rates uneven; base rates are now shown;
  - verdict-level bias was not measured; it is now measured (section 3);
  - "anti-predicts" was too strong; it has been reworded (section 4);
  - combination text read as the verse's own words; it is reworded and labelled;
  - the hora rule missed BJ 21.4b; it has been added;
  - one conflict was noise; it is now a note;
  - time margins are accurate to ±1 min; this is stated;
  - report titles showed raw keys; this is fixed.
- **Review 3:** see section 8.

## 7. Limitations that remain
- Career ranking and combinations show **no predictive value** on public data. Present them as tradition-based guidance,
  not prediction.
- The catalogue still holds lines from the owner-era shortlist (apparel_*, astro_tech, accounts). The catalogue shapes
  base rates, and those rates are shown rather than hidden.
- Domain to line, exposure, the creation/preservation split, and the default houses for path timing are ours (all
  labelled).
- Asset appreciation and access are Unknown. D10 and D4 have no verse. Kalpadruma / BPHS 36 are not coded. The
  friendship-sign dispositor case and Saravali 33.66-80 are skipped.
- Top-line stability at ±15 min is under 50%, so reports must show the birth-time check.
- Asset preservation never reads Strong on random charts (its rules are mostly negative), so read its *relative* place.

## 8. Review 3 and commits
- **Review 3: accept with notes.** It re-ran the metrics, the held-out numbers and all tests, and everything matched.
  It flagged five over-statements, now fixed:
  - base rates were carried but not shown to readers; they are now on the 50-year report's opening page;
  - wins per main planet are 13-52, not 21-51;
  - BJ 21.4b ("fortunate") counted under earning is our reading, now labelled interpretation;
  - the held-out runs used formula .7/.8;
  - the never-first count and the entropy maximum now exclude the two policy lines.
  It found no new bugs.
- **Commits:** 65f710c (build), b537086 (review 1 fixes, amendment pre-registered), ab46db3 (review 2 fixes, write-up),
  and the review 3 commit that adds this section. All are on main via `team.py sync`.
